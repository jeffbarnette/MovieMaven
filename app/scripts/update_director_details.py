"""
Update director details from TMDB API.

This script:
1. Fetches the latest director details from TMDB API for all directors in our database
2. Updates any missing information including death dates, birthdays, biographies, etc.
3. Updates existing information if it has changed in TMDB
"""

import os
import sys
from datetime import datetime

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app, db
from app.models import Director
from app.utils.tmdb import get_actor_details  # Note: We use the same TMDB API function as it works for directors too

def update_director_details():
    """Update all director details from TMDB for each director in the database"""
    app = create_app()
    
    with app.app_context():
        # Get all directors in the database
        directors = Director.query.all()
        total_directors = len(directors)
        print(f"Found {total_directors} directors in the database")
        
        # Track what we've updated
        updated_directors = 0
        updated_fields = {
            'deathday': 0,
            'birthday': 0,
            'biography': 0,
            'profile_path': 0,
            'place_of_birth': 0,
            'gender': 0,
            'popularity': 0,
            'filmography': 0,
            'name': 0
        }
        
        for i, director in enumerate(directors):
            if i % 10 == 0:
                print(f"Processing director {i+1}/{total_directors}...")
            
            # Skip directors without a TMDB ID
            if not director.tmdb_id:
                print(f"Skipping director '{director.name}' - no TMDB ID")
                continue
            
            # Get the latest director details from TMDB
            director_details = get_actor_details(director.tmdb_id)  # Using actor API endpoint for directors
            if not director_details:
                print(f"Could not fetch details for director {director.name} (TMDB ID: {director.tmdb_id})")
                continue
            
            # Track if we updated anything for this director
            director_updated = False
            
            # Update name if different
            if director_details.get('name') and director_details['name'] != director.name:
                print(f"Updating name for director {director.tmdb_id}: '{director.name}' -> '{director_details['name']}'")
                director.name = director_details['name']
                updated_fields['name'] += 1
                director_updated = True
            
            # Update deathday
            if director_details.get('deathday'):
                try:
                    if director_details['deathday']:  # Check if not None or empty string
                        # Parse TMDB date format (YYYY-MM-DD)
                        death_date = datetime.strptime(director_details['deathday'], '%Y-%m-%d')
                        
                        # Update if we don't have a death date or if it has changed
                        if not director.deathday or director.deathday.date() != death_date.date():
                            old_date = director.deathday.strftime('%Y-%m-%d') if director.deathday else "None"
                            new_date = death_date.strftime('%Y-%m-%d')
                            print(f"Updating deathday for {director.name}: {old_date} -> {new_date}")
                            director.deathday = death_date
                            updated_fields['deathday'] += 1
                            director_updated = True
                except (ValueError, TypeError) as e:
                    print(f"Error parsing death date for {director.name}: {e}")
            
            # Update birthday
            if director_details.get('birthday'):
                try:
                    if director_details['birthday']:  # Check if not None or empty string
                        # Parse TMDB date format (YYYY-MM-DD)
                        birth_date = datetime.strptime(director_details['birthday'], '%Y-%m-%d')
                        
                        # Update if we don't have a birth date or if it has changed
                        if not director.birthday or director.birthday.date() != birth_date.date():
                            old_date = director.birthday.strftime('%Y-%m-%d') if director.birthday else "None"
                            new_date = birth_date.strftime('%Y-%m-%d')
                            print(f"Updating birthday for {director.name}: {old_date} -> {new_date}")
                            director.birthday = birth_date
                            updated_fields['birthday'] += 1
                            director_updated = True
                except (ValueError, TypeError) as e:
                    print(f"Error parsing birth date for {director.name}: {e}")
            
            # Update profile path
            if director_details.get('profile_path'):
                if director_details['profile_path'] != director.profile_path:
                    director.profile_path = director_details['profile_path']
                    updated_fields['profile_path'] += 1
                    director_updated = True
            
            # Update biography
            if director_details.get('biography') and director_details['biography'] != director.biography:
                # Only update if TMDB has a biography and it's different from what we have
                # (including if we have none)
                director.biography = director_details['biography']
                updated_fields['biography'] += 1
                director_updated = True
            
            # Update place of birth
            if director_details.get('place_of_birth') and director_details['place_of_birth'] != director.place_of_birth:
                director.place_of_birth = director_details['place_of_birth']
                updated_fields['place_of_birth'] += 1
                director_updated = True
            
            # Update popularity
            if director_details.get('popularity') and director_details['popularity'] != director.popularity:
                director.popularity = director_details['popularity']
                updated_fields['popularity'] += 1
                director_updated = True
            
            # Update gender
            if director_details.get('gender') and director_details['gender'] != director.gender:
                director.gender = director_details['gender']
                updated_fields['gender'] += 1
                director_updated = True
            
            # Update filmography
            if director_details.get('movie_credits') and director_details['movie_credits'] != director.filmography:
                director.filmography = director_details['movie_credits']
                updated_fields['filmography'] += 1
                director_updated = True
                
            if director_updated:
                updated_directors += 1
                
            # Commit every 20 directors to avoid large transactions
            if (i + 1) % 20 == 0:
                db.session.commit()
                print(f"Committed changes for {i+1} directors so far")
                
        # Final commit
        db.session.commit()
        
        print("\nUpdate completed:")
        print(f"- Total directors processed: {total_directors}")
        print(f"- Directors with updated information: {updated_directors}")
        print("- Updated fields breakdown:")
        for field, count in updated_fields.items():
            print(f"  - {field}: {count}")

if __name__ == "__main__":
    update_director_details()
