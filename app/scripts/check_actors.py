"""
Check the actors associated with a specific movie.

This script helps diagnose actor-movie association issues by displaying
all actors associated with a particular movie.
"""

import os
import sys

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app
from app.models import Movie, Actor

def check_movie_actors(movie_title='1917'):
    """Display all actors associated with the specified movie"""
    app = create_app()
    
    with app.app_context():
        # Find the movie by title
        movie = Movie.query.filter_by(title=movie_title).first()
        
        if movie:
            print(f"Movie: {movie.title}")
            print(f"Total actors associated: {movie.actors.count()}")
            print("\nActors in this movie:")
            for actor in movie.actors:
                print(f"- {actor.name}")
        else:
            print(f"Movie '{movie_title}' not found in database.")

if __name__ == "__main__":
    # You could add argument parsing here to check different movies
    check_movie_actors()
