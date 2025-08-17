"""
Update actor details from TMDB API.

This script:
1. Fetches the latest actor details from TMDB API for all actors in our database
2. Updates any missing information including death dates, birthdays, biographies, etc.
3. Updates existing information if it has changed in TMDB
"""

import os
import sys
from datetime import datetime

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app, db
from app.models import Actor
from app.utils.tmdb import get_actor_details

def update_actor_details():
    """Update all actor details from TMDB for each actor in the database"""
    app = create_app()
    
    with app.app_context():
        # Get all actors in the database
        actors = Actor.query.all()
        total_actors = len(actors)
        print(f"Found {total_actors} actors in the database")
        
        # Track what we've updated
        updated_actors = 0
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
        
        for i, actor in enumerate(actors):
            if i % 10 == 0:
                print(f"Processing actor {i+1}/{total_actors}...")
            
            # Skip actors without a TMDB ID
            if not actor.tmdb_id:
                print(f"Skipping actor '{actor.name}' - no TMDB ID")
                continue
            
            # Get the latest actor details from TMDB
            actor_details = get_actor_details(actor.tmdb_id)
            if not actor_details:
                print(f"Could not fetch details for actor {actor.name} (TMDB ID: {actor.tmdb_id})")
                continue
            
            # Track if we updated anything for this actor
            actor_updated = False
            
            # Update name if different
            if actor_details.get('name') and actor_details['name'] != actor.name:
                print(f"Updating name for actor {actor.tmdb_id}: '{actor.name}' -> '{actor_details['name']}'")
                actor.name = actor_details['name']
                updated_fields['name'] += 1
                actor_updated = True
            
            # Update deathday
            if actor_details.get('deathday'):
                try:
                    if actor_details['deathday']:  # Check if not None or empty string
                        # Parse TMDB date format (YYYY-MM-DD)
                        death_date = datetime.strptime(actor_details['deathday'], '%Y-%m-%d')
                        
                        # Update if we don't have a death date or if it has changed
                        if not actor.deathday or actor.deathday.date() != death_date.date():
                            old_date = actor.deathday.strftime('%Y-%m-%d') if actor.deathday else "None"
                            new_date = death_date.strftime('%Y-%m-%d')
                            print(f"Updating deathday for {actor.name}: {old_date} -> {new_date}")
                            actor.deathday = death_date
                            updated_fields['deathday'] += 1
                            actor_updated = True
                except (ValueError, TypeError) as e:
                    print(f"Error parsing death date for {actor.name}: {e}")
            
            # Update birthday
            if actor_details.get('birthday'):
                try:
                    if actor_details['birthday']:  # Check if not None or empty string
                        # Parse TMDB date format (YYYY-MM-DD)
                        birth_date = datetime.strptime(actor_details['birthday'], '%Y-%m-%d')
                        
                        # Update if we don't have a birth date or if it has changed
                        if not actor.birthday or actor.birthday.date() != birth_date.date():
                            old_date = actor.birthday.strftime('%Y-%m-%d') if actor.birthday else "None"
                            new_date = birth_date.strftime('%Y-%m-%d')
                            print(f"Updating birthday for {actor.name}: {old_date} -> {new_date}")
                            actor.birthday = birth_date
                            updated_fields['birthday'] += 1
                            actor_updated = True
                except (ValueError, TypeError) as e:
                    print(f"Error parsing birth date for {actor.name}: {e}")
            
            # Update profile path
            if actor_details.get('profile_path'):
                if actor_details['profile_path'] != actor.profile_path:
                    actor.profile_path = actor_details['profile_path']
                    updated_fields['profile_path'] += 1
                    actor_updated = True
            
            # Update biography
            if actor_details.get('biography') and actor_details['biography'] != actor.biography:
                # Only update if TMDB has a biography and it's different from what we have
                # (including if we have none)
                actor.biography = actor_details['biography']
                updated_fields['biography'] += 1
                actor_updated = True
            
            # Update place of birth
            if actor_details.get('place_of_birth') and actor_details['place_of_birth'] != actor.place_of_birth:
                actor.place_of_birth = actor_details['place_of_birth']
                updated_fields['place_of_birth'] += 1
                actor_updated = True
            
            # Update popularity
            if actor_details.get('popularity') and actor_details['popularity'] != actor.popularity:
                actor.popularity = actor_details['popularity']
                updated_fields['popularity'] += 1
                actor_updated = True
            
            # Update gender
            if actor_details.get('gender') and actor_details['gender'] != actor.gender:
                actor.gender = actor_details['gender']
                updated_fields['gender'] += 1
                actor_updated = True
            
            # Update filmography
            if actor_details.get('movie_credits') and actor_details['movie_credits'] != actor.filmography:
                actor.filmography = actor_details['movie_credits']
                updated_fields['filmography'] += 1
                actor_updated = True
                
            if actor_updated:
                updated_actors += 1
                
            # Commit every 20 actors to avoid large transactions
            if (i + 1) % 20 == 0:
                db.session.commit()
                print(f"Committed changes for {i+1} actors so far")
                
        # Final commit
        db.session.commit()
        
        print("\nUpdate completed:")
        print(f"- Total actors processed: {total_actors}")
        print(f"- Actors with updated information: {updated_actors}")
        print("- Updated fields breakdown:")
        for field, count in updated_fields.items():
            print(f"  - {field}: {count}")

if __name__ == "__main__":
    update_actor_details()
