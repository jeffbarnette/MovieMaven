import os
import pandas as pd
from datetime import datetime
from flask import current_app
from app import db
from app.models import Movie, Actor, Director, Genre, Studio, Trailer
from app.utils.tmdb import search_movie, get_movie_details, get_movie_trailers, get_actor_details, get_genres, get_studio_details

def parse_date(date_str):
    """Parse date string from CSV into datetime object"""
    if not date_str or pd.isna(date_str) or date_str == '(null)':
        return None
    
    try:
        # Try parsing with timezone info
        return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S %z')
    except ValueError:
        try:
            # Try without timezone info
            return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            try:
                # Try just date
                return datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                return None

def import_movie_collection(csv_path):
    """Import movie collection from CSV file"""
    # Read the CSV file
    df = pd.read_csv(csv_path)
    
    # Get genres from TMDB API for reference
    all_tmdb_genres = {genre['name']: genre['id'] for genre in get_genres()}
    
    # Track how many movies we've imported
    imported_count = 0
    
    # Process each row in the CSV
    for _, row in df.iterrows():
        try:
            # Check if movie already exists
            existing_movie = Movie.query.filter_by(imdb_id=row['IMDb ID']).first()
            if existing_movie:
                continue
            
            # Create new movie record
            movie = Movie(
                title=row['Title'],
                original_title=row['Original Title'] if not pd.isna(row['Original Title']) else row['Title'],
                tagline=row['Tagline'] if not pd.isna(row['Tagline']) else None,
                release_date=parse_date(row['Release Date']),
                certificate=row['Certificate'] if not pd.isna(row['Certificate']) else None,
                director=row['Director'] if not pd.isna(row['Director']) else None,
                homepage=row['Homepage'] if not pd.isna(row['Homepage']) and row['Homepage'] != '(null)' else None,
                overview=row['Overview'] if not pd.isna(row['Overview']) else None,
                budget=int(row['Budget']) if not pd.isna(row['Budget']) else 0,
                imdb_id=row['IMDb ID'],
                duration=int(row['Duration']) if not pd.isna(row['Duration']) else None,
                tmdb_rating=float(row['TMDb Rating']) if not pd.isna(row['TMDb Rating']) else None,
                tmdb_votes=int(row['TMDb Votes']) if not pd.isna(row['TMDb Votes']) else None,
                review=row['Review'] if not pd.isna(row['Review']) else None,
                review_date=parse_date(row['Review Date']) if not pd.isna(row['Review Date']) else None,
                catalog_date=parse_date(row['Catalog Date']) if not pd.isna(row['Catalog Date']) else datetime.utcnow()
            )
            
            # Add movie to session early to avoid relationship warnings
            db.session.add(movie)
            db.session.flush()
            
            # Search for movie in TMDB to get additional details
            search_results = search_movie(movie.title, 
                                          movie.release_date.year if movie.release_date else None)
            
            if search_results:
                # Try to find an exact match by IMDB ID first
                tmdb_movie = None
                imdb_match_found = False
                
                # Check the first 5 results (or fewer if less are returned)
                results_to_check = min(len(search_results), 5)
                
                current_app.logger.debug(f"Checking {results_to_check} results for IMDB match with {movie.imdb_id}")
                
                for i in range(results_to_check):
                    result = search_results[i]
                    # Get details for this result to check external IDs
                    movie_details = get_movie_details(result['id'])
                    
                    if movie_details and 'external_ids' in movie_details:
                        tmdb_imdb_id = movie_details['external_ids'].get('imdb_id')
                        current_app.logger.debug(f"Checking result {i+1}: {result['title']} ({result.get('release_date', 'unknown')}) - IMDB ID: {tmdb_imdb_id}")
                        
                        if tmdb_imdb_id and tmdb_imdb_id == movie.imdb_id:
                            tmdb_movie = result
                            imdb_match_found = True
                            current_app.logger.info(f"Found exact IMDB match for {movie.title}: {tmdb_imdb_id}")
                            break
                
                # If no IMDB match found, use the most relevant result (first one)
                if not imdb_match_found:
                    tmdb_movie = search_results[0]
                    current_app.logger.warning(f"No IMDB match found for {movie.title} ({movie.imdb_id}). Using first result: {tmdb_movie['title']}")
                
                movie.tmdb_id = tmdb_movie['id']
                
                # Get detailed movie info
                movie_details = get_movie_details(movie.tmdb_id)
                if movie_details:
                    # Add poster and backdrop paths
                    movie.poster_path = movie_details.get('poster_path')
                    movie.backdrop_path = movie_details.get('backdrop_path')
                    
                    # Process genres
                    for genre_data in movie_details.get('genres', []):
                        # Check if genre already exists in database
                        genre = Genre.query.filter_by(tmdb_id=genre_data['id']).first()
                        if not genre:
                            genre = Genre(
                                name=genre_data['name'],
                                tmdb_id=genre_data['id']
                            )
                            db.session.add(genre)
                            db.session.flush()  # Get ID without committing
                        
                        # Add genre to movie if not already associated
                        if genre not in movie.genres:
                            movie.genres.append(genre)
                    
                    # Process production companies (studios)
                    for studio_data in movie_details.get('production_companies', []):
                        # Check if studio already exists in database by TMDB ID or name
                        studio = Studio.query.filter_by(tmdb_id=studio_data['id']).first() or \
                                 Studio.query.filter_by(name=studio_data['name']).first()
                                 
                        if not studio:
                            try:
                                studio = Studio(
                                    name=studio_data['name'],
                                    tmdb_id=studio_data['id'],
                                    logo_path=studio_data.get('logo_path'),
                                    origin_country=studio_data.get('origin_country')
                                )
                                db.session.add(studio)
                                db.session.flush()  # Get ID without committing
                            except Exception as e:
                                current_app.logger.warning(f"Could not create studio {studio_data['name']}: {str(e)}")
                                # Try to fetch again in case of race condition
                                studio = Studio.query.filter_by(name=studio_data['name']).first()
                        
                        # Add studio to movie if we have a valid studio and it's not already associated
                        if studio and studio not in movie.studios:
                            try:
                                movie.studios.append(studio)
                            except Exception as e:
                                current_app.logger.warning(f"Could not add studio {studio.name} to movie: {str(e)}")
                    
                    # Process cast (actors)
                    if 'credits' in movie_details and 'cast' in movie_details['credits']:
                        # Process the top 30 actors for each movie
                        for actor_data in movie_details['credits']['cast'][:30]:
                            # Check if actor already exists in database
                            actor = Actor.query.filter_by(tmdb_id=actor_data['id']).first()
                            if not actor:
                                # Get detailed actor info
                                actor_details = get_actor_details(actor_data['id'])
                                if actor_details:
                                    try:
                                        actor = Actor(
                                            name=actor_details['name'],
                                            tmdb_id=actor_details['id'],
                                            profile_path=actor_details.get('profile_path'),
                                            biography=actor_details.get('biography'),
                                            birthday=parse_date(actor_details.get('birthday')),
                                            deathday=parse_date(actor_details.get('deathday')),
                                            place_of_birth=actor_details.get('place_of_birth'),
                                            popularity=actor_details.get('popularity'),
                                            gender=actor_details.get('gender'),
                                            filmography=actor_details.get('movie_credits')  # Store complete filmography
                                        )
                                        db.session.add(actor)
                                        db.session.flush()  # Get ID without committing
                                        current_app.logger.debug(f"Created actor: {actor.name} (ID: {actor.id})")
                                    except Exception as e:
                                        current_app.logger.warning(f"Failed to create actor {actor_details.get('name')}: {str(e)}")
                                        actor = None
                                
                            # Add actor to movie if not already associated
                            if actor and actor not in movie.actors:
                                try:
                                    movie.actors.append(actor)
                                    current_app.logger.debug(f"Added actor {actor.name} to movie {movie.title}")
                                except Exception as e:
                                    current_app.logger.warning(f"Failed to add actor {actor.name} to movie {movie.title}: {str(e)}")
                    
                    # Process crew (directors)
                    if 'credits' in movie_details and 'crew' in movie_details['credits']:
                        # Process directors (crew members with job "Director")
                        for crew_member in movie_details['credits']['crew']:
                            if crew_member.get('job') == 'Director':
                                # Check if director already exists in database
                                director = Director.query.filter_by(tmdb_id=crew_member['id']).first()
                                if not director:
                                    # Get detailed director info (using the same actor_details API)
                                    director_details = get_actor_details(crew_member['id'])
                                    if director_details:
                                        try:
                                            director = Director(
                                                name=director_details['name'],
                                                tmdb_id=director_details['id'],
                                                profile_path=director_details.get('profile_path'),
                                                biography=director_details.get('biography'),
                                                birthday=parse_date(director_details.get('birthday')),
                                                deathday=parse_date(director_details.get('deathday')),
                                                place_of_birth=director_details.get('place_of_birth'),
                                                popularity=director_details.get('popularity'),
                                                gender=director_details.get('gender'),
                                                filmography=director_details.get('movie_credits')  # Store complete filmography
                                            )
                                            db.session.add(director)
                                            db.session.flush()  # Get ID without committing
                                            current_app.logger.debug(f"Created director: {director.name} (ID: {director.id})")
                                        except Exception as e:
                                            current_app.logger.warning(f"Failed to create director {director_details.get('name')}: {str(e)}")
                                            director = None
                                
                                # Add director to movie if not already associated
                                if director and director not in movie.directors:
                                    try:
                                        movie.directors.append(director)
                                        current_app.logger.debug(f"Added director {director.name} to movie {movie.title}")
                                    except Exception as e:
                                        current_app.logger.warning(f"Failed to add director {director.name} to movie {movie.title}: {str(e)}")
                                        
                        # Update the legacy director field from the directors relationship
                        director_names = [director.name for director in movie.directors]
                        if director_names:
                            movie.director = ', '.join(director_names)
                    
                    # Process trailers
                    trailers = get_movie_trailers(movie.tmdb_id)
                    for trailer_data in trailers:
                        # Check if trailer already exists
                        existing_trailer = Trailer.query.filter_by(
                            movie_id=movie.id,
                            key=trailer_data['key']
                        ).first()
                        
                        if not existing_trailer:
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
            
            # Commit the transaction
            db.session.commit()
            imported_count += 1
            
            # Log progress
            if imported_count % 10 == 0:
                current_app.logger.info(f"Imported {imported_count} movies so far...")
                
        except Exception as e:
            # Log error and continue with the next movie
            current_app.logger.error(f"Error importing movie '{row['Title']}': {str(e)}")
            db.session.rollback()
    
    return imported_count
