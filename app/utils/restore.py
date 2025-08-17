import os
import csv
import zipfile
import tempfile
from datetime import datetime
from flask import current_app
from app import db
from app.models import Movie, Actor, Genre, Studio, Settings
from app.utils.import_csv import import_movie_collection, parse_date

def restore_from_backup(zip_path):
    """Restore database from a MovieMaven backup ZIP file"""
    result = {
        'success': False,
        'message': '',
        'stats': {
            'movies': 0,
            'actors': 0,
            'genres': 0,
            'studios': 0,
            'settings': 0
        }
    }
    
    # Create a temporary directory to extract files
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Extract the ZIP file
            with zipfile.ZipFile(zip_path, 'r') as backup_zip:
                backup_zip.extractall(temp_dir)
            
            # Check for required files
            expected_files = ['movies.csv', 'actors.csv', 'genres.csv', 'studios.csv', 'settings.csv']
            for file in expected_files:
                if not os.path.exists(os.path.join(temp_dir, file)):
                    result['message'] = f"Invalid backup: Missing {file}"
                    return result
            
            # Start a transaction to ensure database consistency
            try:
                # Import settings first (to preserve theme, etc.)
                settings_path = os.path.join(temp_dir, 'settings.csv')
                result['stats']['settings'] = import_settings(settings_path)
                
                # Import genres (needed for movie relationships)
                genres_path = os.path.join(temp_dir, 'genres.csv')
                result['stats']['genres'] = import_genres(genres_path)
                
                # Import studios (needed for movie relationships)
                studios_path = os.path.join(temp_dir, 'studios.csv')
                result['stats']['studios'] = import_studios(studios_path)
                
                # Import actors (needed for movie relationships)
                actors_path = os.path.join(temp_dir, 'actors.csv')
                result['stats']['actors'] = import_actors(actors_path)
                
                # Import movies (will establish relationships)
                movies_path = os.path.join(temp_dir, 'movies.csv')
                result['stats']['movies'] = import_movie_collection(movies_path)
                
                # Commit all changes
                db.session.commit()
                result['success'] = True
                result['message'] = "Backup restored successfully"
                
            except Exception as e:
                db.session.rollback()
                result['message'] = f"Error restoring backup: {str(e)}"
                current_app.logger.error(f"Error restoring backup: {str(e)}")
        
        except Exception as e:
            result['message'] = f"Error processing backup file: {str(e)}"
            current_app.logger.error(f"Error processing backup file: {str(e)}")
    
    return result

def import_settings(csv_path):
    """Import settings from CSV"""
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Check if setting already exists
            setting = Settings.query.filter_by(key=row['key']).first()
            
            if setting:
                # Update existing setting
                setting.value = row['value']
            else:
                # Create new setting
                setting = Settings(key=row['key'], value=row['value'])
                db.session.add(setting)
            
            count += 1
    
    return count

def import_genres(csv_path):
    """Import genres from CSV"""
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Check if genre already exists
            genre = Genre.query.filter_by(tmdb_id=row['tmdb_id']).first()
            
            if not genre:
                # Create new genre
                genre = Genre(
                    name=row['name'],
                    tmdb_id=int(row['tmdb_id'])
                )
                db.session.add(genre)
                count += 1
    
    return count

def import_studios(csv_path):
    """Import studios from CSV"""
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Check if studio already exists
            studio = Studio.query.filter_by(tmdb_id=row['tmdb_id']).first()
            
            if not studio:
                # Create new studio
                studio = Studio(
                    name=row['name'],
                    tmdb_id=int(row['tmdb_id']),
                    logo_path=row['logo_path'] if row['logo_path'] else None,
                    origin_country=row['origin_country'] if row['origin_country'] else None
                )
                db.session.add(studio)
                count += 1
    
    return count

def import_actors(csv_path):
    """Import actors from CSV"""
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Check if actor already exists
            actor = Actor.query.filter_by(tmdb_id=row['tmdb_id']).first()
            
            if actor:
                # Update existing actor's favorite status
                is_favorite = row['is_favorite'] == '1'
                if actor.is_favorite != is_favorite:
                    actor.is_favorite = is_favorite
            else:
                # Create new actor
                actor = Actor(
                    name=row['name'],
                    tmdb_id=int(row['tmdb_id']),
                    profile_path=row['profile_path'] if row['profile_path'] else None,
                    biography=row['biography'] if row['biography'] else None,
                    birthday=parse_date(row['birthday']) if row['birthday'] else None,
                    deathday=parse_date(row['deathday']) if row['deathday'] else None,
                    place_of_birth=row['place_of_birth'] if row['place_of_birth'] else None,
                    popularity=float(row['popularity']) if row['popularity'] else None,
                    gender=int(row['gender']) if row['gender'] else None,
                    is_favorite=row['is_favorite'] == '1'
                )
                db.session.add(actor)
                count += 1
    
    return count
