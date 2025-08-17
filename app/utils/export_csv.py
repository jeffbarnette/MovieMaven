import os
import csv
from datetime import datetime
from flask import current_app
from app.models import Movie

def export_movie_collection():
    """Export movie collection to CSV file"""
    # Create export directory if it doesn't exist
    export_dir = os.path.join(current_app.instance_path, 'exports')
    os.makedirs(export_dir, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    filename = f'MovieCollection_{timestamp}.csv'
    filepath = os.path.join(export_dir, filename)
    
    # CSV headers matching the original CSV format
    headers = [
        'Title', 'Catalog Date', 'Original Title', 'Tagline', 'Release Date', 
        'Certificate', 'Director', 'Homepage', 'Overview', 'Budget', 
        'IMDb ID', 'Duration', 'TMDb Rating', 'TMDb Votes', 
        'Review', 'Review Date', 'Show', 'Season', 'Episode'
    ]
    
    # Fetch all movies from database
    movies = Movie.query.all()
    
    # Write to CSV file
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        for movie in movies:
            writer.writerow({
                'Title': movie.title,
                'Catalog Date': movie.catalog_date.strftime('%Y-%m-%d %H:%M:%S') if movie.catalog_date else '',
                'Original Title': movie.original_title or movie.title,
                'Tagline': movie.tagline or '',
                'Release Date': movie.release_date.strftime('%Y-%m-%d %H:%M:%S') if movie.release_date else '',
                'Certificate': movie.certificate or '',
                'Director': ', '.join([director.name for director in movie.directors]) if movie.directors else '',
                'Homepage': movie.homepage or '(null)',
                'Overview': movie.overview or '',
                'Budget': movie.budget or 0,
                'IMDb ID': movie.imdb_id or '',
                'Duration': movie.duration or 0,
                'TMDb Rating': movie.tmdb_rating or '',
                'TMDb Votes': movie.tmdb_votes or 0,
                'Review': movie.review or '',
                'Review Date': movie.review_date.strftime('%Y-%m-%d %H:%M:%S') if movie.review_date else '',
                'Show': '',
                'Season': '',
                'Episode': ''
            })
    
    # Log the export
    current_app.logger.info(f"Exported {len(movies)} movies to {filepath}")
    
    return filepath
