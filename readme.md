# AniList Anime Manager

A comprehensive anime information management system that fetches data from AniList API and provides a beautiful web interface for browsing, editing, and managing anime collections.

## Features

- 🎌 **Fetch anime data from AniList** by ID
- 🖼️ **Beautiful card-based grid layout** with posters
- 🔍 **Search and filter** by title, genre, and status
- 📝 **Edit anime information** directly in the UI
- 💾 **JSON storage** for all anime data
- 🔄 **Track pending updates** that need to be refreshed
- 📊 **Detailed anime pages** with synopsis, episodes, links, and related shows
- 🎨 **Modern responsive design** with gradient backgrounds

## Data Collected

For each anime, the system collects:
- Poster image (high quality)
- Title in multiple languages (Romaji, English, Native)
- Episodes list with titles
- Full synopsis
- Start and end dates
- Number of episodes
- Airing status
- Genres
- Average score
- Related shows
- External links (Official site, Crunchyroll, Netflix, YouTube)

## Installation

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Visit `http://localhost:5000` in your browser.

### Docker

```bash
# Build and run with Docker Compose
docker-compose up -d

# Or build manually
docker build -t anime-manager .
docker run -p 5000:5000 -v $(pwd)/data:/app/data anime-manager
```

### Vercel Deployment

1. Install Vercel CLI:
```bash
npm i -g vercel
```

2. Deploy:
```bash
vercel --prod
```

**Note:** For Vercel deployment, you may need to use a cloud database (like MongoDB Atlas or PostgreSQL) instead of JSON files for persistent storage, as Vercel's serverless functions have read-only filesystems.

## Usage

### Fetching Anime

1. Enter an AniList anime ID in the input field
2. Click "Fetch from AniList"
3. The anime will be added to your collection

**Example IDs to try:**
- 21 (One Piece)
- 16498 (Attack on Titan)
- 11061 (Hunter x Hunter)
- 30276 (One Punch Man)

### Searching and Filtering

- Use the search box to find anime by title
- Filter by genre or status
- Results update in real-time

### Viewing Details

Click any anime card to see:
- Full synopsis
- Episode information
- External streaming links
- Related shows
- Edit form for manual updates

### Editing Data

1. Click an anime card
2. Scroll to the edit section
3. Modify title or synopsis
4. Click "Save Changes"

### Exporting Data

Click "Export JSON" to download your entire anime collection as a JSON file.

## API Endpoints

- `GET /api/anime` - Get all anime (supports query params: query, genre, status)
- `GET /api/anime/<id>` - Get specific anime
- `PUT /api/anime/<id>` - Update anime
- `DELETE /api/anime/<id>` - Delete anime
- `POST /api/fetch/<id>` - Fetch from AniList
- `GET /api/genres` - Get all genres
- `GET /api/pending` - Get pending updates
- `POST /api/pending` - Add pending update
- `GET /api/export` - Export data as JSON

## Project Structure

```
anime-manager/
├── app.py                  # Flask backend
├── templates/
│   └── index.html         # Frontend UI
├── static/                # Static assets (created at runtime)
├── anime_data.json        # Anime database
├── pending_updates.json   # Update queue
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── vercel.json          # Vercel deployment config
└── README.md            # This file
```

## Technologies

- **Backend:** Python, Flask, Requests
- **Frontend:** HTML, CSS, JavaScript (Vanilla)
- **API:** AniList GraphQL API
- **Storage:** JSON files
- **Deployment:** Docker, Vercel

## Environment Variables

- `FLASK_ENV` - Set to "production" for production deployment
- `FLASK_APP` - Set to "app.py"

## Notes

- The pending updates feature tracks anime IDs that need to be refreshed
- All data is stored in JSON format for portability
- The system uses AniList's public GraphQL API (no API key required)
- Images are loaded directly from AniList's CDN

## License

MIT License - Feel free to use and modify as needed!

## Credits

Data provided by [AniList](https://anilist.co/)