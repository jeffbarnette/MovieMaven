# MovieMaven

MovieMaven is a beautiful, minimalistic Flask web application for managing and displaying your movie collection. It features cover art display, detailed movie information, and browsing by actors, directors, genres, and studios.

![MovieMaven Screenshot](docs/images/MovieMaven.png)

## Features

- **Beautiful UI**: Clean, responsive design with both light and dark modes
- **Movie Collection**: Browse your entire movie library with cover art
- **Actor Profiles**: View actor details and filmography
- **Director Profiles**: Browse directors and their filmographies
- **Genre & Studio Views**: Filter movies by genre or production studio
- **Search**: Comprehensive search across movies, actors, directors, genres, and studios
- **Password Protection**: Secure your settings page with optional passcode protection
- **Data Import/Export**: Import from CSV files and export your collection with full backup options
- **TMDB Integration**: Automatically fetch movie details, cover art, and actor information
- **Mobile Friendly**: Responsive design works on all devices

## Requirements

- Python 3.12.6
- Flask
- SQLAlchemy
- TMDB API Key (already in .env file)

## Installation

### Option 1: Standard Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd MovieMaven
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Initialize the database:
   ```
   flask --app run.py init-db
   ```

4. Run the application:
   ```
   python run.py
   ```

5. Open your browser and navigate to:
   ```
   http://127.0.0.1:5000/
   ```

### Option 2: Docker Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd MovieMaven
   ```

2. Create a `.env` file with your TMDB API key (if you haven't already):
   ```
   echo "TMDB_API_KEY=your_api_key_here" > .env
   ```

3. Build and start the Docker container in the background:
   ```
   docker-compose up -d
   ```

4. Open your browser and navigate to:
   ```
   http://localhost:8000/
   ```

#### Docker Compose Commands

```bash
# Start the container (if already built)
docker-compose start

# Stop the container (keeps the container)
docker-compose stop

# Stop and remove the container
docker-compose down

# View container logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# Rebuild the container (after code changes)
docker-compose up -d --build

# Restart the container
docker-compose restart
```

#### Docker without docker-compose

Alternatively, you can use plain Docker commands:

```bash
# Build the image
docker build -t moviemaven .

# Run the container in the background
docker run -d --name moviemaven -p 8000:5000 \
  -v $(pwd)/instance:/app/instance \
  -v $(pwd)/.env:/app/.env \
  moviemaven

# Stop the container
docker stop moviemaven

# Start an existing container
docker start moviemaven

# Restart the container
docker restart moviemaven

# View container logs
docker logs moviemaven

# Follow logs in real-time
docker logs -f moviemaven

# Remove the container
docker rm moviemaven

# Remove the container (forced)
docker rm -f moviemaven
```

## Importing Your Movie Collection

1. Navigate to the Settings page
2. Under "Import Data", click "Choose CSV file..." and select your movie collection CSV. Note there is a sample CSV file in the data directory.
3. Click "Import"

The application will process your CSV file and use the TMDB API to fetch additional details for each movie, including cover art, actor information, genres, and studios.

## CSV Format

The CSV file should contain the following columns:

```
Title,Catalog Date,Original Title,Tagline,Release Date,Certificate,Director,Homepage,Overview,Budget,IMDb ID,Duration,TMDb Rating,TMDb Votes,Review,Review Date,Show,Season,Episode
```

Note: The `Director` column can contain a comma-separated list of director names. When importing, the system will also try to match these directors with TMDB data and create proper movie-director relationships.

## Theme Switching

Toggle between light and dark modes using the switch in the Settings page. Your preference will be saved for future visits.

## Reset Database

If you need to start fresh, MovieMaven provides a Reset Database option in the Settings page under Data Management. This feature:

- Deletes all movies, actors, genres, and studios from the database
- Clears all settings (except theme preference)
- Provides a confirmation modal to prevent accidental deletion

To use this feature:
1. Navigate to the Settings page
2. Scroll to the Data Management section
3. Click the "Reset Database" button in the danger zone
4. Confirm your choice in the warning modal

## Project Structure

```
MovieMaven/
├── app/
│   ├── models/          # Database models
│   ├── routes/          # Route handlers
│   ├── static/          # CSS, JavaScript, images
│   ├── templates/       # HTML templates
│   ├── utils/           # Utility functions
│   └── __init__.py      # Flask app factory
├── instance/            # Instance-specific files (database)
├── data/                # CSV data files
├── requirements.txt     # Dependencies
├── run.py              # Application entry point
└── README.md           # This file
```

## Database Migrations

MovieMaven uses Flask-Migrate (based on Alembic) to manage database schema changes. When changes are made to the database models, you need to create and apply migrations.

### First-time Migration Setup

If you haven't initialized migrations yet:

```bash
flask db init
```

This creates a `migrations` directory with the necessary files for migration management.

### Creating and Applying Migrations

Whenever you make changes to the database models (like adding, removing, or modifying fields):

1. Create a migration:
   ```bash
   flask db migrate -m "Description of the changes"
   ```
   This analyzes your models and creates a migration script in the `migrations/versions` directory.

2. Apply the migration to update your database:
   ```bash
   flask db upgrade
   ```
   This applies the changes to your database schema.

3. If needed, you can revert to a previous version:
   ```bash
   flask db downgrade
   ```

### Common Migration Commands

- `flask db current`: Shows the current revision of the database
- `flask db history`: Shows the migration history
- `flask db show <revision>`: Shows details of a specific revision

### Resetting Migrations and Starting Fresh

If you encounter issues with migrations or want to start over with a clean database:

1. Stop any running containers (if using Docker)
   ```bash
   docker-compose down
   ```

2. Delete the migrations directory and database file
   ```bash
   rm -rf migrations instance/moviemaven.sqlite
   ```

3. Rebuild and start the container (if using Docker)
   ```bash
   docker-compose up -d --build
   ```

4. Initialize a new migrations repository
   ```bash
   # Standard installation
   flask db init
   
   # With Docker
   docker-compose exec moviemaven flask db init
   ```

5. Create initial migration
   ```bash
   # Standard installation
   flask db migrate -m "Initial migration"
   
   # With Docker
   docker-compose exec moviemaven flask db migrate -m "Initial migration"
   ```

6. Apply the migration
   ```bash
   # Standard installation
   flask db upgrade
   
   # With Docker
   docker-compose exec moviemaven flask db upgrade
   ```

7. Initialize the database
   ```bash
   # Standard installation
   flask --app run.py init-db
   
   # With Docker
   docker-compose exec moviemaven flask --app run.py init-db
   ```

This process gives you a clean slate with all current models properly set up in the database.

## Utility Scripts

MovieMaven includes several utility scripts to help maintain and fix your movie database. These scripts are located in the `app/scripts/` directory and can be run from the command line.

### Fetching Movie Trailers

If you need to fetch trailers for movies in your database:

```bash
# When using docker-compose
docker-compose exec moviemaven python /app/app/scripts/fetch_trailers.py

# Without docker
python app/scripts/fetch_trailers.py
```

This script:
- Looks for all movies with TMDB IDs
- Fetches trailers from TMDB for movies that don't already have trailers
- Adds the trailer information to the database

### Fixing Actor-Movie Associations

If you notice incorrect actors showing up for certain movies:

```bash
# When using docker-compose
docker-compose exec moviemaven python /app/app/scripts/fix_actor_associations.py

# Without docker
python app/scripts/fix_actor_associations.py
```

This script:
- Clears all existing movie-actor associations in the database
- Fetches correct cast information from TMDB for each movie
- Rebuilds proper actor-movie relationships (up to 30 actors per movie)
- Provides a report of changes made

### Fixing Director-Movie Associations

To populate or fix director associations for movies:

```bash
# When using docker-compose
docker-compose exec moviemaven python /app/app/scripts/fix_director_associations.py

# Without docker
python app/scripts/fix_director_associations.py
```

This script:
- Clears all existing movie-director associations in the database
- Fetches correct director information from TMDB for each movie
- Rebuilds proper director-movie relationships
- Updates the legacy director field for backward compatibility
- Provides a report of changes made

### Updating Actor Details

To update actor information from TMDB, including birth dates, death dates, and filmography:

```bash
# When using docker-compose
docker-compose exec moviemaven python /app/app/scripts/update_actor_details.py

# Without docker
python app/scripts/update_actor_details.py
```

This script:
- Fetches the latest information from TMDB for all actors in your database
- Updates missing death dates, allowing for accurate age display
- Updates any other outdated or missing actor information (biography, birthplace, etc.)
- Provides a detailed report of all changes made

### Updating Director Details

To update director information from TMDB, including birth dates, death dates, and filmography:

```bash
# When using docker-compose
docker-compose exec moviemaven python /app/app/scripts/update_director_details.py

# Without docker
python app/scripts/update_director_details.py
```

This script:
- Fetches the latest information from TMDB for all directors in your database
- Updates missing death dates, allowing for accurate age display
- Updates any other outdated or missing director information (biography, birthplace, etc.)
- Provides a detailed report of all changes made

### Checking Movie Actors

To verify which actors are associated with a specific movie:

```bash
# When using docker-compose (default checks "1917")
docker-compose exec moviemaven python /app/app/scripts/check_actors.py

# Without docker
python app/scripts/check_actors.py
```

This script:
- Finds a specific movie by title (defaults to "1917")
- Lists all actors associated with that movie
- Shows the total count of actors

### Fixing Movie Data with IMDB ID Matching

MovieMaven now includes tools to fix movie data issues caused by incorrect TMDB matches. This is particularly useful when movies with similar titles get mixed up (e.g., remakes, movies with the same title from different years).

#### How It Works

The new matching algorithm:
1. Searches for movies by title and year to get potential matches
2. Examines multiple results (up to 5) looking for an exact IMDB ID match
3. Uses the correctly matched data to fix movie details, cast, trailers, etc.

#### Using the Movie Fix Commands

MovieMaven provides CLI commands to find and fix movies with data issues:

```bash
# With Docker - List all movies
docker-compose exec moviemaven flask movies list

# Find a specific movie by title (e.g., "Ghost in the Shell")
docker-compose exec moviemaven flask movies find-by-title "Ghost in the Shell"

# Find a movie by IMDB ID
docker-compose exec moviemaven flask movies find-by-imdb "tt1219827"

# Fix a specific movie by ID
docker-compose exec moviemaven flask movies fix 123

# Scan and fix all movies with mismatched IMDB IDs
docker-compose exec moviemaven flask movies fix-all
```

Without Docker:

```bash
flask movies list
flask movies find-by-title "Ghost in the Shell"
flask movies find-by-imdb "tt1219827"
flask movies fix 123
flask movies fix-all
```

These commands help resolve issues where a movie's data (cast, details, etc.) doesn't match its IMDB ID due to TMDB search matching errors.

## Technologies Used

- **Backend**: Flask, SQLAlchemy, Flask-Migrate
- **Frontend**: HTML5, CSS3, JavaScript
- **Data**: SQLite, CSV
- **API**: TMDB API for movie data
- **Styling**: Custom CSS with light/dark mode support

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE.md) file for details.
