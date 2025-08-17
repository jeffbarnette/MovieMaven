from flask import Blueprint, render_template, request, abort
from sqlalchemy import desc, asc
from app.models import Movie, Settings, Trailer

bp = Blueprint('movie', __name__, url_prefix='/movies')

@bp.route('/')
def list_movies():
    """List all movies in the collection with sorting options"""
    page = request.args.get('page', 1, type=int)
    sort = request.args.get('sort', 'alpha_asc')
    per_page = 24  # Number of movies per page
    
    # Apply sorting based on parameter
    if sort == 'alpha_asc':
        movies_query = Movie.query.order_by(Movie.title.asc())
    elif sort == 'alpha_desc':
        movies_query = Movie.query.order_by(Movie.title.desc())
    elif sort == 'rating_desc':
        movies_query = Movie.query.order_by(Movie.tmdb_rating.desc().nullslast())
    elif sort == 'rating_asc':
        movies_query = Movie.query.order_by(Movie.tmdb_rating.asc().nullsfirst())
    elif sort == 'date_desc':
        movies_query = Movie.query.order_by(Movie.release_date.desc().nullslast())
    elif sort == 'date_asc':
        movies_query = Movie.query.order_by(Movie.release_date.asc().nullsfirst())
    else:
        # Default sorting
        movies_query = Movie.query.order_by(Movie.title.asc())
    
    movies = movies_query.paginate(page=page, per_page=per_page)
    total_count = Movie.query.count()
    theme = Settings.get_setting('theme', 'light')
    
    # Get rating display preferences
    show_user_rating = Settings.get_setting('show_user_rating', 'true') == 'true'
    show_mpaa_rating = Settings.get_setting('show_mpaa_rating', 'true') == 'true'
    
    return render_template(
        'movies/list.html', 
        movies=movies,
        total_count=total_count,
        theme=theme,
        title="All Movies",
        sort=sort,
        show_user_rating=show_user_rating,
        show_mpaa_rating=show_mpaa_rating
    )

@bp.route('/<int:id>')
def movie_detail(id):
    """View details for a specific movie"""
    movie = Movie.query.get_or_404(id)
    theme = Settings.get_setting('theme', 'light')
    
    # Get the first trailer (if any) for this movie
    trailer = Trailer.query.filter_by(movie_id=id).filter_by(site='YouTube').first()
    
    return render_template(
        'movies/detail.html',
        movie=movie,
        theme=theme,
        title=movie.title,
        trailer=trailer
    )
