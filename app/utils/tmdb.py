import os
import time
import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from flask import current_app

# Base URLs for TMDB API
TMDB_API_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/"

# Configure retries for requests
def create_session_with_retries(retries=3, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504]):
    """Create a requests session with retry functionality"""
    session = requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        allowed_methods={"GET"},
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

# Create a session with retries
tmdb_session = create_session_with_retries()

def get_tmdb_api_key():
    """Get the TMDB API key from the environment or app config"""
    return current_app.config.get('TMDB_API_KEY')

def search_movie(title, year=None):
    """Search for a movie by title and optionally year"""
    api_key = get_tmdb_api_key()
    url = f"{TMDB_API_BASE_URL}/search/movie"
    
    params = {
        'api_key': api_key,
        'query': title,
        'include_adult': 'false',
        'language': 'en-US',
    }
    
    if year:
        params['year'] = year
    
    try:
        # Use session with retry logic
        response = tmdb_session.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            results = response.json().get('results', [])
            return results
        else:
            current_app.logger.warning(f"TMDB API error: {response.status_code} for movie '{title}'")
    except Exception as e:
        current_app.logger.warning(f"TMDB API request failed for movie '{title}': {str(e)}")
        # Add a small delay before the next request
        time.sleep(0.5)
    
    return []

def get_movie_details(movie_id):
    """Get detailed information about a movie by its TMDB ID"""
    api_key = get_tmdb_api_key()
    url = f"{TMDB_API_BASE_URL}/movie/{movie_id}"
    
    params = {
        'api_key': api_key,
        'language': 'en-US',
        'append_to_response': 'credits,videos,images,external_ids'
    }
    
    try:
        # Use session with retry logic
        response = tmdb_session.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            current_app.logger.warning(f"TMDB API error: {response.status_code} for movie ID {movie_id}")
    except Exception as e:
        current_app.logger.warning(f"TMDB API request failed for movie ID {movie_id}: {str(e)}")
        # Add a small delay before the next request
        time.sleep(0.5)
    
    return None

def get_movie_cast(movie_id):
    """Get the cast for a movie by its TMDB ID"""
    movie_details = get_movie_details(movie_id)
    if movie_details and 'credits' in movie_details:
        return movie_details['credits'].get('cast', [])
    return []

def get_movie_trailers(movie_id):
    """Get the trailers for a movie by its TMDB ID"""
    movie_details = get_movie_details(movie_id)
    
    if movie_details and 'videos' in movie_details:
        videos = movie_details['videos'].get('results', [])
        # Filter for YouTube trailers and official videos
        trailers = [
            video for video in videos 
            if video.get('site', '').lower() == 'youtube' and 
               video.get('type', '').lower() in ['trailer', 'teaser'] and
               video.get('official', True)
        ]
        return trailers
    return []

def get_actor_details(actor_id):
    """Get detailed information about an actor by their TMDB ID"""
    api_key = get_tmdb_api_key()
    url = f"{TMDB_API_BASE_URL}/person/{actor_id}"
    
    params = {
        'api_key': api_key,
        'language': 'en-US',
        'append_to_response': 'movie_credits,images'
    }
    
    try:
        # Use session with retry logic
        response = tmdb_session.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            current_app.logger.warning(f"TMDB API error: {response.status_code} for actor ID {actor_id}")
    except Exception as e:
        current_app.logger.warning(f"TMDB API request failed for actor ID {actor_id}: {str(e)}")
        # Add a small delay before the next request
        time.sleep(0.5)
    
    return None

def get_studio_details(studio_id):
    """Get detailed information about a studio by its TMDB ID"""
    api_key = get_tmdb_api_key()
    url = f"{TMDB_API_BASE_URL}/company/{studio_id}"
    
    params = {
        'api_key': api_key,
        'language': 'en-US'
    }
    
    try:
        # Use session with retry logic
        response = tmdb_session.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            current_app.logger.warning(f"TMDB API error: {response.status_code} for studio ID {studio_id}")
    except Exception as e:
        current_app.logger.warning(f"TMDB API request failed for studio ID {studio_id}: {str(e)}")
        # Add a small delay before the next request
        time.sleep(0.5)
    
    return None

def get_genres():
    """Get list of all movie genres from TMDB"""
    api_key = get_tmdb_api_key()
    url = f"{TMDB_API_BASE_URL}/genre/movie/list"
    
    params = {
        'api_key': api_key,
        'language': 'en-US'
    }
    
    try:
        # Use session with retry logic
        response = tmdb_session.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            return response.json().get('genres', [])
        else:
            current_app.logger.warning(f"TMDB API error: {response.status_code} when fetching genres")
    except Exception as e:
        current_app.logger.warning(f"TMDB API request failed when fetching genres: {str(e)}")
        # Add a small delay before the next request
        time.sleep(0.5)
    
    return []

def get_image_url(path, size='w500'):
    """Get the full URL for an image from TMDB"""
    if not path:
        return None
    return f"{TMDB_IMAGE_BASE_URL}{size}{path}"
