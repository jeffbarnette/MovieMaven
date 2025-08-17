import os
import sys
from flask import current_app

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app, db
from app.models import Movie, Trailer
from app.utils.tmdb import get_movie_trailers

def fetch_trailers_for_all_movies():
    """Fetch and save trailers for all movies in the database"""
    app = create_app()
    
    with app.app_context():
        # Get all movies with TMDB IDs
        movies = Movie.query.filter(Movie.tmdb_id.isnot(None)).all()
        total_count = len(movies)
        
        print(f"Found {total_count} movies with TMDB IDs. Fetching trailers...")
        
        movies_with_trailers = 0
        trailers_added = 0
        
        for index, movie in enumerate(movies):
            # Show progress
            if index % 10 == 0:
                print(f"Processing movie {index + 1}/{total_count}...")
                
            # Skip if movie already has trailers
            existing_trailers = Trailer.query.filter_by(movie_id=movie.id).count()
            if existing_trailers > 0:
                movies_with_trailers += 1
                continue
                
            # Get trailers from TMDB
            trailers = get_movie_trailers(movie.tmdb_id)
            
            # Save trailers to database
            for trailer_data in trailers:
                trailer = Trailer(
                    movie_id=movie.id,
                    name=trailer_data.get('name', 'Trailer'),
                    site=trailer_data.get('site', 'YouTube'),
                    key=trailer_data.get('key'),
                    type=trailer_data.get('type', 'Trailer'),
                    official=trailer_data.get('official', True),
                    size=trailer_data.get('size', 1080)
                )
                db.session.add(trailer)
                trailers_added += 1
            
            # Commit every 20 movies to avoid large transactions
            if index % 20 == 19:
                db.session.commit()
        
        # Final commit for any remaining changes
        db.session.commit()
        
        print(f"Completed trailer fetch!")
        print(f"{movies_with_trailers} movies already had trailers.")
        print(f"Added {trailers_added} new trailers.")
        
if __name__ == '__main__':
    fetch_trailers_for_all_movies()
