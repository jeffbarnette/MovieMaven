"""
Fix incorrect actor-movie associations in the MovieMaven database.

This script:
1. Clears all existing movie-actor associations
2. Re-creates the associations correctly based on TMDB data
"""

import os
import sys

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app, db
from app.models import Movie, Actor
from app.utils.tmdb import get_movie_details

def fix_movie_actor_associations():
    """Fix incorrect actor-movie associations in the database by rebuilding from TMDB data"""
    app = create_app()
    
    with app.app_context():
        # 1. Count existing movie-actor associations
        movie_actor_count = db.session.query(db.Table('movie_actor', db.metadata)).count()
        print(f"Current movie-actor associations: {movie_actor_count}")
        
        # 2. Get all movies with TMDB IDs
        movies = Movie.query.filter(Movie.tmdb_id.isnot(None)).all()
        print(f"Found {len(movies)} movies with TMDB IDs")
        
        # 3. Clear all existing movie-actor associations
        db.session.execute(db.text("DELETE FROM movie_actor"))
        db.session.commit()
        print("Cleared all movie-actor associations")
        
        # 4. Rebuild movie-actor associations from TMDB data
        fixed_count = 0
        actor_not_found_count = 0
        
        for i, movie in enumerate(movies, 1):
            if i % 50 == 0:
                print(f"Processed {i}/{len(movies)} movies...")
            
            # Get movie details from TMDB
            movie_details = get_movie_details(movie.tmdb_id)
            
            if movie_details and 'credits' in movie_details and 'cast' in movie_details['credits']:
                for actor_data in movie_details['credits']['cast'][:30]:  # Top 30 actors per movie
                    # Find the actor in our database
                    actor = Actor.query.filter_by(tmdb_id=actor_data['id']).first()
                    
                    if actor:
                        # Associate actor with movie
                        if actor not in movie.actors:
                            movie.actors.append(actor)
                            fixed_count += 1
                    else:
                        actor_not_found_count += 1
        
        # 5. Commit all changes
        db.session.commit()
        
        # 6. Report final results
        movie_actor_count_after = db.session.query(db.Table('movie_actor', db.metadata)).count()
        print(f"\nResults:")
        print(f"- Created {fixed_count} correct movie-actor associations")
        print(f"- Actors not found in database: {actor_not_found_count}")
        print(f"- Total movie-actor associations now: {movie_actor_count_after}")

if __name__ == "__main__":
    fix_movie_actor_associations()
