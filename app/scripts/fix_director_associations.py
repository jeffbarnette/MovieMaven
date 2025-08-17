"""
Fix incorrect director-movie associations in the MovieMaven database.

This script:
1. Clears all existing movie-director associations
2. Re-creates the associations correctly based on TMDB data
3. Updates the legacy director field for backward compatibility
"""

import os
import sys

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app, db
from app.models import Movie, Director
from app.utils.tmdb import get_movie_details

def fix_movie_director_associations():
    """Fix incorrect director-movie associations in the database by rebuilding from TMDB data"""
    app = create_app()
    
    with app.app_context():
        # 1. Count existing movie-director associations
        movie_director_count = db.session.query(db.Table('movie_director', db.metadata)).count()
        print(f"Current movie-director associations: {movie_director_count}")
        
        # 2. Get all movies with TMDB IDs
        movies = Movie.query.filter(Movie.tmdb_id.isnot(None)).all()
        print(f"Found {len(movies)} movies with TMDB IDs")
        
        # 3. Clear all existing movie-director associations
        db.session.execute(db.text("DELETE FROM movie_director"))
        db.session.commit()
        print("Cleared all movie-director associations")
        
        # 4. Rebuild movie-director associations from TMDB data
        fixed_count = 0
        director_not_found_count = 0
        director_created_count = 0
        
        for i, movie in enumerate(movies, 1):
            if i % 50 == 0:
                print(f"Processed {i}/{len(movies)} movies...")
            
            # Get movie details from TMDB
            movie_details = get_movie_details(movie.tmdb_id)
            
            if movie_details and 'credits' in movie_details and 'crew' in movie_details['credits']:
                # Find directors in the crew
                for crew_member in movie_details['credits']['crew']:
                    if crew_member.get('job') == 'Director':
                        # Find the director in our database
                        director = Director.query.filter_by(tmdb_id=crew_member['id']).first()
                        
                        if director:
                            # Associate director with movie
                            if director not in movie.directors:
                                movie.directors.append(director)
                                fixed_count += 1
                        else:
                            # Director doesn't exist yet, we could create it here
                            # but that would require importing get_actor_details
                            # Just keep count for now
                            director_not_found_count += 1
                
                # Update legacy director field
                if movie.directors:
                    director_names = [director.name for director in movie.directors]
                    movie.director = ', '.join(director_names)
        
        # 5. Commit all changes
        db.session.commit()
        
        # 6. Report final results
        movie_director_count_after = db.session.query(db.Table('movie_director', db.metadata)).count()
        print(f"\nResults:")
        print(f"- Created {fixed_count} correct movie-director associations")
        print(f"- Directors not found in database: {director_not_found_count}")
        print(f"- Total movie-director associations now: {movie_director_count_after}")

if __name__ == "__main__":
    fix_movie_director_associations()
