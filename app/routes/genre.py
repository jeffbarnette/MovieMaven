from flask import Blueprint, render_template, request, abort
from app.models import Genre, Settings, Movie

bp = Blueprint('genre', __name__, url_prefix='/genres')

@bp.route('/')
def list_genres():
    """List all genres in the collection"""
    genres = Genre.query.order_by(Genre.name).all()
    total_count = Genre.query.count()
    theme = Settings.get_setting('theme', 'light')
    
    return render_template(
        'genres/list.html', 
        genres=genres,
        total_count=total_count,
        theme=theme,
        title="All Genres"
    )

@bp.route('/<int:id>')
def genre_detail(id):
    """View movies for a specific genre"""
    genre = Genre.query.get_or_404(id)
    page = request.args.get('page', 1, type=int)
    sort = request.args.get('sort', 'alpha_asc')
    per_page = 24  # Number of movies per page
    
    # Apply sorting based on parameter
    if sort == 'alpha_asc':
        movies_query = genre.movies.order_by(Movie.title.asc())
    elif sort == 'alpha_desc':
        movies_query = genre.movies.order_by(Movie.title.desc())
    elif sort == 'rating_desc':
        movies_query = genre.movies.order_by(Movie.tmdb_rating.desc().nullslast())
    elif sort == 'rating_asc':
        movies_query = genre.movies.order_by(Movie.tmdb_rating.asc().nullsfirst())
    elif sort == 'date_desc':
        movies_query = genre.movies.order_by(Movie.release_date.desc().nullslast())
    elif sort == 'date_asc':
        movies_query = genre.movies.order_by(Movie.release_date.asc().nullsfirst())
    else:
        # Default sorting
        movies_query = genre.movies.order_by(Movie.title.asc())
    
    movies = movies_query.paginate(page=page, per_page=per_page)
    theme = Settings.get_setting('theme', 'light')
    
    # Get rating display preferences
    show_user_rating = Settings.get_setting('show_user_rating', 'true') == 'true'
    show_mpaa_rating = Settings.get_setting('show_mpaa_rating', 'true') == 'true'
    
    return render_template(
        'genres/detail.html',
        genre=genre,
        movies=movies,
        theme=theme,
        title=f"Genre: {genre.name}",
        sort=sort,
        show_user_rating=show_user_rating,
        show_mpaa_rating=show_mpaa_rating
    )
