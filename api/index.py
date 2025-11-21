from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import requests
from datetime import datetime
from pathlib import Path

app = Flask(__name__, 
            static_folder=os.path.join(os.path.dirname(__file__), '..', 'static'),
            template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'))
CORS(app)

# Use /tmp for serverless environments
DATA_FILE = '/tmp/anime_data.json'
UPDATES_FILE = '/tmp/pending_updates.json'

# AniList GraphQL endpoint
ANILIST_API = 'https://graphql.anilist.co'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data(data):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_pending_updates():
    if os.path.exists(UPDATES_FILE):
        with open(UPDATES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'ids': [], 'last_check': None}

def save_pending_updates(updates):
    os.makedirs(os.path.dirname(UPDATES_FILE), exist_ok=True)
    with open(UPDATES_FILE, 'w', encoding='utf-8') as f:
        json.dump(updates, f, indent=2)

def fetch_anime_from_anilist(anime_id):
    query = '''
    query ($id: Int) {
      Media (id: $id, type: ANIME) {
        id
        title {
          romaji
          english
          native
        }
        coverImage {
          extraLarge
          large
        }
        episodes
        description
        startDate {
          year
          month
          day
        }
        endDate {
          year
          month
          day
        }
        status
        genres
        averageScore
        relations {
          edges {
            relationType
            node {
              id
              title {
                romaji
              }
            }
          }
        }
        externalLinks {
          site
          url
        }
        streamingEpisodes {
          title
          thumbnail
          url
        }
      }
    }
    '''
    
    variables = {'id': anime_id}
    
    try:
        response = requests.post(ANILIST_API, json={'query': query, 'variables': variables})
        response.raise_for_status()
        data = response.json()
        
        if 'errors' in data:
            return None
            
        media = data['data']['Media']
        
        # Format dates
        start_date = None
        if media['startDate'] and media['startDate']['year']:
            start_date = f"{media['startDate']['year']}-{media['startDate']['month'] or 1:02d}-{media['startDate']['day'] or 1:02d}"
        
        end_date = None
        if media['endDate'] and media['endDate']['year']:
            end_date = f"{media['endDate']['year']}-{media['endDate']['month'] or 1:02d}-{media['endDate']['day'] or 1:02d}"
        
        # Extract external links
        links = {
            'official': None,
            'crunchyroll': None,
            'netflix': None,
            'youtube': None
        }
        
        if media['externalLinks']:
            for link in media['externalLinks']:
                site = link['site'].lower()
                if 'official' in site:
                    links['official'] = link['url']
                elif 'crunchyroll' in site:
                    links['crunchyroll'] = link['url']
                elif 'netflix' in site:
                    links['netflix'] = link['url']
                elif 'youtube' in site:
                    links['youtube'] = link['url']
        
        # Format episodes
        episodes = []
        if media['streamingEpisodes']:
            for ep in media['streamingEpisodes']:
                episodes.append({
                    'title': ep['title'],
                    'thumbnail': ep['thumbnail'],
                    'url': ep['url']
                })
        
        # Format related shows
        related = []
        if media['relations'] and media['relations']['edges']:
            for edge in media['relations']['edges']:
                related.append({
                    'id': edge['node']['id'],
                    'title': edge['node']['title']['romaji'],
                    'relation': edge['relationType']
                })
        
        anime_data = {
            'id': media['id'],
            'poster': media['coverImage']['extraLarge'] or media['coverImage']['large'],
            'title': {
                'romaji': media['title']['romaji'],
                'english': media['title']['english'],
                'native': media['title']['native']
            },
            'episodes': episodes,
            'synopsis': media['description'],
            'start_date': start_date,
            'end_date': end_date,
            'number_of_episodes': media['episodes'],
            'status': media['status'],
            'genres': media['genres'],
            'average_score': media['averageScore'],
            'related_shows': related,
            'links': links,
            'last_updated': datetime.now().isoformat()
        }
        
        return anime_data
        
    except Exception as e:
        print(f"Error fetching anime {anime_id}: {str(e)}")
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/anime', methods=['GET'])
def get_all_anime():
    data = load_data()
    
    # Apply filters
    query = request.args.get('query', '').lower()
    genre = request.args.get('genre', '')
    status = request.args.get('status', '')
    
    filtered = []
    for anime_id, anime in data.items():
        if query:
            title_match = any(query in str(t).lower() for t in anime['title'].values() if t)
            if not title_match:
                continue
        
        if genre and genre not in anime.get('genres', []):
            continue
            
        if status and anime.get('status') != status:
            continue
        
        filtered.append(anime)
    
    return jsonify(filtered)

@app.route('/api/anime/<int:anime_id>', methods=['GET'])
def get_anime(anime_id):
    data = load_data()
    anime = data.get(str(anime_id))
    
    if anime:
        return jsonify(anime)
    return jsonify({'error': 'Anime not found'}), 404

@app.route('/api/anime/<int:anime_id>', methods=['PUT'])
def update_anime(anime_id):
    data = load_data()
    anime_data = request.json
    
    anime_data['id'] = anime_id
    anime_data['last_updated'] = datetime.now().isoformat()
    
    data[str(anime_id)] = anime_data
    save_data(data)
    
    return jsonify({'success': True, 'anime': anime_data})

@app.route('/api/anime/<int:anime_id>', methods=['DELETE'])
def delete_anime(anime_id):
    data = load_data()
    
    if str(anime_id) in data:
        del data[str(anime_id)]
        save_data(data)
        return jsonify({'success': True})
    
    return jsonify({'error': 'Anime not found'}), 404

@app.route('/api/fetch/<int:anime_id>', methods=['POST'])
def fetch_anime(anime_id):
    anime_data = fetch_anime_from_anilist(anime_id)
    
    if anime_data:
        data = load_data()
        data[str(anime_id)] = anime_data
        save_data(data)
        
        # Remove from pending updates if exists
        pending = load_pending_updates()
        if anime_id in pending['ids']:
            pending['ids'].remove(anime_id)
            save_pending_updates(pending)
        
        return jsonify({'success': True, 'anime': anime_data})
    
    return jsonify({'error': 'Failed to fetch anime from AniList'}), 404

@app.route('/api/pending', methods=['GET'])
def get_pending_updates():
    pending = load_pending_updates()
    return jsonify(pending)

@app.route('/api/pending', methods=['POST'])
def add_pending_update():
    anime_id = request.json.get('anime_id')
    
    if not anime_id:
        return jsonify({'error': 'anime_id required'}), 400
    
    pending = load_pending_updates()
    if anime_id not in pending['ids']:
        pending['ids'].append(anime_id)
        pending['last_check'] = datetime.now().isoformat()
        save_pending_updates(pending)
    
    return jsonify({'success': True, 'pending': pending})

@app.route('/api/genres', methods=['GET'])
def get_genres():
    data = load_data()
    genres = set()
    
    for anime in data.values():
        if 'genres' in anime and anime['genres']:
            genres.update(anime['genres'])
    
    return jsonify(sorted(list(genres)))

@app.route('/api/export', methods=['GET'])
def export_data():
    data = load_data()
    return jsonify(data)

# Vercel serverless handler
def handler(request):
    with app.request_context(request.environ):
        return app.full_dispatch_request()
