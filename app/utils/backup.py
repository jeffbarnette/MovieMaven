import os
import csv
import zipfile
import tempfile
from datetime import datetime
from flask import current_app
from app.models import Movie, Actor, Genre, Studio, Settings
from app.utils.export_csv import export_movie_collection

def create_backup_zip():
    """Create a comprehensive backup of all database tables as CSV files in a ZIP archive"""
    # Generate timestamp for backup filename
    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    backup_filename = f'MovieMavenBackup_{timestamp}.zip'
    
    # Create export directory if it doesn't exist
    export_dir = os.path.join(current_app.instance_path, 'exports')
    os.makedirs(export_dir, exist_ok=True)
    
    # Full path for the zip file
    zip_path = os.path.join(export_dir, backup_filename)
    
    # Get the movie CSV path (using existing functionality)
    movies_csv_path = export_movie_collection()
    
    # Create a temporary directory for our CSVs
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create CSV files for other tables
        actors_csv_path = export_actors_to_csv(temp_dir)
        genres_csv_path = export_genres_to_csv(temp_dir)
        studios_csv_path = export_studios_to_csv(temp_dir)
        settings_csv_path = export_settings_to_csv(temp_dir)
        
        # Create the ZIP file
        with zipfile.ZipFile(zip_path, 'w') as backup_zip:
            # Add the movies CSV (from existing function)
            backup_zip.write(
                movies_csv_path, 
                arcname='movies.csv'
            )
            
            # Add other CSVs
            backup_zip.write(actors_csv_path, arcname='actors.csv')
            backup_zip.write(genres_csv_path, arcname='genres.csv')
            backup_zip.write(studios_csv_path, arcname='studios.csv')
            backup_zip.write(settings_csv_path, arcname='settings.csv')
    
    # Log the backup creation
    current_app.logger.info(f"Created backup ZIP at {zip_path}")
    
    return zip_path

def export_actors_to_csv(export_dir):
    """Export actors table to CSV"""
    filepath = os.path.join(export_dir, 'actors.csv')
    
    # CSV headers for actors
    headers = [
        'id', 'name', 'tmdb_id', 'profile_path', 'biography', 
        'birthday', 'deathday', 'place_of_birth', 'popularity', 
        'gender', 'is_favorite'
    ]
    
    # Fetch all actors from database
    actors = Actor.query.all()
    
    # Write to CSV file
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        for actor in actors:
            writer.writerow({
                'id': actor.id,
                'name': actor.name,
                'tmdb_id': actor.tmdb_id,
                'profile_path': actor.profile_path or '',
                'biography': actor.biography or '',
                'birthday': actor.birthday.strftime('%Y-%m-%d') if actor.birthday else '',
                'deathday': actor.deathday.strftime('%Y-%m-%d') if actor.deathday else '',
                'place_of_birth': actor.place_of_birth or '',
                'popularity': actor.popularity or 0,
                'gender': actor.gender or 0,
                'is_favorite': 1 if actor.is_favorite else 0
            })
    
    return filepath

def export_genres_to_csv(export_dir):
    """Export genres table to CSV"""
    filepath = os.path.join(export_dir, 'genres.csv')
    
    # CSV headers for genres
    headers = ['id', 'name', 'tmdb_id']
    
    # Fetch all genres from database
    genres = Genre.query.all()
    
    # Write to CSV file
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        for genre in genres:
            writer.writerow({
                'id': genre.id,
                'name': genre.name,
                'tmdb_id': genre.tmdb_id
            })
    
    return filepath

def export_studios_to_csv(export_dir):
    """Export studios table to CSV"""
    filepath = os.path.join(export_dir, 'studios.csv')
    
    # CSV headers for studios
    headers = ['id', 'name', 'tmdb_id', 'logo_path', 'origin_country']
    
    # Fetch all studios from database
    studios = Studio.query.all()
    
    # Write to CSV file
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        for studio in studios:
            writer.writerow({
                'id': studio.id,
                'name': studio.name,
                'tmdb_id': studio.tmdb_id,
                'logo_path': studio.logo_path or '',
                'origin_country': studio.origin_country or ''
            })
    
    return filepath

def export_settings_to_csv(export_dir):
    """Export settings table to CSV"""
    filepath = os.path.join(export_dir, 'settings.csv')
    
    # CSV headers for settings
    headers = ['key', 'value']
    
    # Fetch all settings from database
    settings = Settings.query.all()
    
    # Write to CSV file
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        for setting in settings:
            writer.writerow({
                'key': setting.key,
                'value': setting.value
            })
    
    return filepath
