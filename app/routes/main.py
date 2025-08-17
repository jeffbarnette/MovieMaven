from flask import Blueprint, render_template, request
from app import db
from app.models import Movie, Actor, Director, Genre, Studio, Settings
from sqlalchemy import or_

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """Home page route"""
    # Get counts for the home page
    movies_count = Movie.query.count()
    actors_count = Actor.query.count()
    directors_count = Director.query.count()
    genres_count = Genre.query.count()
    studios_count = Studio.query.count()
    
    # Check if database is empty (no movies, actors, directors, genres, studios)
    is_empty = (movies_count == 0 and actors_count == 0 and directors_count == 0 and genres_count == 0 and studios_count == 0)
    
    # Get the top 100 highest rated movies
    top_rated_movies = Movie.query.filter(Movie.tmdb_rating != None).order_by(Movie.tmdb_rating.desc()).limit(100).all()
    
    # Get top 100 actors associated with highest rated movies
    popular_actors = Actor.query\
        .join(Actor.movies)\
        .filter(Movie.tmdb_rating != None)\
        .group_by(Actor.id)\
        .order_by(db.func.max(Movie.tmdb_rating).desc(), db.func.count(Movie.id).desc())\
        .limit(100).all()
    
    # Get top 100 directors associated with highest rated movies
    popular_directors = Director.query\
        .join(Director.movies)\
        .filter(Movie.tmdb_rating != None)\
        .group_by(Director.id)\
        .order_by(db.func.max(Movie.tmdb_rating).desc(), db.func.count(Movie.id).desc())\
        .limit(100).all()
    
    # Get all genres for the carousel
    genres = Genre.query.order_by(Genre.name).all()
    
    # Get theme preference
    theme = Settings.get_setting('theme', 'light')
    
    # Get rating display preferences
    show_user_rating = Settings.get_setting('show_user_rating', 'true') == 'true'
    show_mpaa_rating = Settings.get_setting('show_mpaa_rating', 'true') == 'true'
    
    return render_template(
        'index.html', 
        movies_count=movies_count,
        actors_count=actors_count,
        directors_count=directors_count,
        genres_count=genres_count,
        studios_count=studios_count,
        latest_movies=top_rated_movies,
        popular_actors=popular_actors,
        popular_directors=popular_directors,
        genres=genres,
        theme=theme,
        is_empty=is_empty,
        show_user_rating=show_user_rating,
        show_mpaa_rating=show_mpaa_rating
    )

@bp.route('/search')
def search():
    """Search route for searching across movies, actors, directors, genres and studios"""
    # Get the search query
    query = request.args.get('q', '')
    
    if not query or len(query.strip()) == 0:
        return render_template('search/results.html', 
                            query='', 
                            movies=[], 
                            actors=[], 
                            directors=[], 
                            genres=[], 
                            studios=[], 
                            total_results=0,
                            theme=Settings.get_setting('theme', 'light'))
    
    # Search in movies (title and overview)
    movies = Movie.query.filter(
        or_(
            Movie.title.ilike(f'%{query}%'),
            Movie.overview.ilike(f'%{query}%')
        )
    ).order_by(Movie.title).all()
    
    # Search in actors (name and place of birth only, not biography to avoid cross-references)
    actors = Actor.query.filter(
        or_(
            Actor.name.ilike(f'%{query}%'),
            Actor.place_of_birth.ilike(f'%{query}%')
        )
    ).order_by(Actor.name).all()
    
    # Search in directors (name and place of birth only, not biography to avoid cross-references)
    directors = Director.query.filter(
        or_(
            Director.name.ilike(f'%{query}%'),
            Director.place_of_birth.ilike(f'%{query}%')
        )
    ).order_by(Director.name).all()
    
    # Search in genres (name)
    genres = Genre.query.filter(
        Genre.name.ilike(f'%{query}%')
    ).order_by(Genre.name).all()
    
    # Search in studios (name)
    studios = Studio.query.filter(
        Studio.name.ilike(f'%{query}%')
    ).order_by(Studio.name).all()
    
    # Calculate total results
    # Convert any AppenderQuery objects to lists before calculating length
    movies_count = len(movies)
    actors_count = len(actors)
    directors_count = len(directors)
    genres_count = len(genres)
    studios_count = len(studios)
    total_results = movies_count + actors_count + directors_count + genres_count + studios_count
    
    # Get theme preference
    theme = Settings.get_setting('theme', 'light')
    
    return render_template(
        'search/results.html',
        query=query,
        movies=movies,
        actors=actors,
        directors=directors,
        genres=genres,
        studios=studios,
        total_results=total_results,
        theme=theme
    )
