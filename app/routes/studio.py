from flask import Blueprint, render_template, request, abort
from sqlalchemy import text
from app.models import Studio, Settings, Movie

bp = Blueprint('studio', __name__, url_prefix='/studios')

@bp.route('/')
def list_studios():
    """List all studios in the collection with sorting options"""
    sort = request.args.get('sort', 'alpha_asc')
    
    # Apply sorting based on parameter
    if sort == 'alpha_desc':
        studios = Studio.query.order_by(Studio.name.desc()).all()
    elif sort == 'movies_desc':
        # Count movies per studio using func.count
        from sqlalchemy.sql import func
        studios = Studio.query.outerjoin(Studio.movies)\
            .group_by(Studio.id)\
            .order_by(func.count(Movie.id).desc()).all()
    elif sort == 'movies_asc':
        # Count movies per studio using func.count
        from sqlalchemy.sql import func
        studios = Studio.query.outerjoin(Studio.movies)\
            .group_by(Studio.id)\
            .order_by(func.count(Movie.id).asc()).all()
    else:  # Default alpha_asc
        studios = Studio.query.order_by(Studio.name).all()
    
    total_count = Studio.query.count()
    theme = Settings.get_setting('theme', 'light')
    
    return render_template(
        'studios/list.html', 
        studios=studios,
        total_count=total_count,
        theme=theme,
        sort=sort,
        title="All Studios"
    )

@bp.route('/<int:id>')
def studio_detail(id):
    """View movies for a specific studio"""
    studio = Studio.query.get_or_404(id)
    page = request.args.get('page', 1, type=int)
    per_page = 24  # Number of movies per page
    
    movies = studio.movies.order_by(Movie.title).paginate(page=page, per_page=per_page)
    theme = Settings.get_setting('theme', 'light')
    
    return render_template(
        'studios/detail.html',
        studio=studio,
        movies=movies,
        theme=theme,
        title=f"Studio: {studio.name}"
    )
