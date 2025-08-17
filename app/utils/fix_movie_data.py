import time
from flask import current_app
from app import db
from app.models import Movie, Actor, Director, Genre, Studio, Trailer
from app.utils.tmdb import get_movie_details, search_movie, get_movie_trailers
from app.utils.import_csv import parse_date

def fix_movie_tmdb_data(movie_id, force_update=False):
    """
    Fix a movie's TMDB data by re-matching it with the correct TMDB movie using IMDB ID.
    
    Args:
        movie_id (int): The ID of the movie in the database to fix
        force_update (bool): If True, update even if IMDB ID matches
        
    Returns:
        bool: True if the movie was fixed, False otherwise
    """
    # Get the movie from the database
    movie = Movie.query.get(movie_id)
    if not movie:
        current_app.logger.error(f"Movie with ID {movie_id} not found")
        return False
    
    if not movie.imdb_id:
        current_app.logger.error(f"Movie {movie.title} (ID: {movie_id}) has no IMDB ID")
        return False
    
    # Search for movie in TMDB to get results
    search_results = search_movie(movie.title, 
                                movie.release_date.year if movie.release_date else None)
    
    if not search_results:
        current_app.logger.error(f"No TMDB results found for {movie.title}")
        return False
    
    # Try to find an exact match by IMDB ID
    correct_movie_details = None
    correct_tmdb_id = None
    imdb_match_found = False
    
    # Check the first 5 results (or fewer if less are returned)
    results_to_check = min(len(search_results), 5)
    
    current_app.logger.info(f"Checking {results_to_check} results for IMDB match with {movie.imdb_id}")
    
    for i in range(results_to_check):
        result = search_results[i]
        # Get details for this result to check external IDs
        details = get_movie_details(result['id'])
        
        if details and 'external_ids' in details:
            tmdb_imdb_id = details['external_ids'].get('imdb_id')
            current_app.logger.info(f"Checking result {i+1}: {result['title']} ({result.get('release_date', 'unknown')}) - IMDB ID: {tmdb_imdb_id}")
            
            if tmdb_imdb_id and tmdb_imdb_id == movie.imdb_id:
                correct_movie_details = details
                correct_tmdb_id = result['id']
                imdb_match_found = True
                current_app.logger.info(f"Found exact IMDB match for {movie.title}: {tmdb_imdb_id}")
                break
    
    if not imdb_match_found:
        current_app.logger.error(f"No IMDB match found for {movie.title} ({movie.imdb_id})")
        return False
    
    # Check if the movie already has the correct TMDB ID
    if movie.tmdb_id == correct_tmdb_id and not force_update:
        current_app.logger.info(f"Movie {movie.title} already has the correct TMDB ID: {correct_tmdb_id}")
        return True
    
    # Update the movie with correct TMDB data
    try:
        # Update basic movie info
        movie.tmdb_id = correct_tmdb_id
        movie.poster_path = correct_movie_details.get('poster_path')
        movie.backdrop_path = correct_movie_details.get('backdrop_path')
        
        # Clear existing relationships that will be updated
        # Using list() to make a copy since we're modifying the collection during iteration
        for genre in list(movie.genres):
            movie.genres.remove(genre)
            
        for studio in list(movie.studios):
            movie.studios.remove(studio)
            
        for actor in list(movie.actors):
            movie.actors.remove(actor)
        
        # Delete existing trailers
        for trailer in Trailer.query.filter_by(movie_id=movie.id).all():
            db.session.delete(trailer)
        
        # Process genres
        for genre_data in correct_movie_details.get('genres', []):
            # Check if genre exists
            genre = Genre.query.filter_by(tmdb_id=genre_data['id']).first()
            if not genre:
                genre = Genre(
                    name=genre_data['name'],
                    tmdb_id=genre_data['id']
                )
                db.session.add(genre)
                db.session.flush()
            
            # Add genre to movie if not already associated
            if genre not in movie.genres:
                movie.genres.append(genre)
        
        # Process production companies (studios)
        for studio_data in correct_movie_details.get('production_companies', []):
            # Check if studio exists
            studio = Studio.query.filter_by(tmdb_id=studio_data['id']).first()
            if not studio:
                studio = Studio(
                    name=studio_data['name'],
                    tmdb_id=studio_data['id'],
                    logo_path=studio_data.get('logo_path'),
                    origin_country=studio_data.get('origin_country')
                )
                db.session.add(studio)
                db.session.flush()
            
            # Add studio to movie if not already associated
            if studio not in movie.studios:
                movie.studios.append(studio)
        
        # Process cast (actors)
        if 'credits' in correct_movie_details and 'cast' in correct_movie_details['credits']:
            for actor_data in correct_movie_details['credits']['cast'][:10]:  # Limit to top 10 actors
                # Check if actor exists
                actor = Actor.query.filter_by(tmdb_id=actor_data['id']).first()
                if not actor:
                    actor = Actor(
                        name=actor_data['name'],
                        tmdb_id=actor_data['id'],
                        profile_path=actor_data.get('profile_path')
                    )
                    db.session.add(actor)
                    db.session.flush()
                
                # Add actor to movie if not already associated
                if actor not in movie.actors:
                    movie.actors.append(actor)
        
        # Process trailers
        trailers = get_movie_trailers(correct_tmdb_id)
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
        
        # Commit changes
        db.session.commit()
        current_app.logger.info(f"Successfully updated TMDB data for {movie.title}")
        return True
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error updating movie data for {movie.title}: {str(e)}")
        return False

def fix_all_movies(progress_callback=None, force=False):
    """
    Scan all movies in the database and attempt to fix their TMDB data
    
    Args:
        progress_callback (callable): Optional callback function to report progress
                                      Takes params: current_index, total_count, movie_title, status
        force (bool): If True, update all movies regardless of current status
    
    Returns:
        dict: Detailed results of the operation
    """
    movies = Movie.query.all()
    total_movies = len(movies)
    success_count = 0
    failure_count = 0
    skipped_count = 0
    results = {
        'total': total_movies,
        'success': success_count,
        'failure': failure_count,
        'skipped': skipped_count,
        'successes': [],  # List of successfully fixed movies (title, id)
        'failures': [],    # List of movies that failed (title, id, error)
        'skipped': []     # List of movies that were skipped (title, id, reason)
    }
    
    for index, movie in enumerate(movies):
        current_index = index + 1
        current_app.logger.info(f"[{current_index}/{total_movies}] Processing movie: {movie.title} (ID: {movie.id})")
        
        if progress_callback:
            progress_callback(current_index, total_movies, movie.title, "processing")
        
        try:
            # Check if the movie has the necessary data to be fixed
            if not movie.imdb_id:
                current_app.logger.warning(f"Skipping movie: {movie.title} (ID: {movie.id}) - No IMDB ID available")
                skipped_count += 1
                results['skipped'].append((movie.title, movie.id, "No IMDB ID"))
                
                if progress_callback:
                    progress_callback(current_index, total_movies, movie.title, "skipped - no IMDB ID")
                continue
            
            # Attempt to fix the movie
            result = fix_movie_tmdb_data(movie.id, force)
            
            if result:
                success_count += 1
                results['successes'].append((movie.title, movie.id))
                
                if progress_callback:
                    progress_callback(current_index, total_movies, movie.title, "fixed successfully")
            else:
                failure_count += 1
                results['failures'].append((movie.title, movie.id, "No IMDB match found"))
                
                if progress_callback:
                    progress_callback(current_index, total_movies, movie.title, "failed - no IMDB match")
        
        except Exception as e:
            error_msg = str(e)
            current_app.logger.error(f"Error processing movie: {movie.title} (ID: {movie.id}) - {error_msg}")
            failure_count += 1
            results['failures'].append((movie.title, movie.id, error_msg))
            
            if progress_callback:
                progress_callback(current_index, total_movies, movie.title, f"failed - {error_msg}")
        
        # Add a small delay to avoid rate limiting
        time.sleep(1)
    
    # Update the final counts
    results['success'] = success_count
    results['failure'] = failure_count
    results['skipped'] = skipped_count
    
    return results
