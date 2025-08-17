from flask import Blueprint, render_template, request, abort, redirect, url_for, jsonify
from app.models import Director, Settings
from app import db
from datetime import datetime

bp = Blueprint('director', __name__, url_prefix='/directors')

@bp.route('/')
def list_directors():
    """List all directors in the collection"""
    page = request.args.get('page', 1, type=int)
    per_page = 24  # Number of directors per page
    show_favorites = request.args.get('favorites', 'false') == 'true'
    
    query = Director.query
    if show_favorites:
        query = query.filter_by(is_favorite=True)
    
    directors = query.order_by(Director.name).paginate(page=page, per_page=per_page)
    total_count = query.count()
    theme = Settings.get_setting('theme', 'light')
    
    return render_template(
        'directors/list.html', 
        directors=directors,
        total_count=total_count,
        theme=theme,
        show_favorites=show_favorites,
        title="Favorite Directors" if show_favorites else "All Directors"
    )

@bp.route('/<int:id>')
def director_detail(id):
    """View details for a specific director"""
    director = Director.query.get_or_404(id)
    theme = Settings.get_setting('theme', 'light')
    
    # Get TMDB IDs of all movies in collection
    from app.models import Movie
    collection_movie_tmdb_ids = set(m.tmdb_id for m in Movie.query.filter(Movie.tmdb_id.isnot(None)))
    
    # Get today's date for age calculation
    today = datetime.now()
    
    return render_template(
        'directors/detail.html',
        director=director,
        theme=theme,
        collection_movie_tmdb_ids=collection_movie_tmdb_ids,
        title=director.name,
        today=today
    )

@bp.route('/<int:id>/toggle-favorite', methods=['POST'])
def toggle_favorite(id):
    """Toggle favorite status for a director"""
    director = Director.query.get_or_404(id)
    director.is_favorite = not director.is_favorite
    db.session.commit()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'is_favorite': director.is_favorite,
            'id': director.id
        })
    
    # Get the next parameter or default to the director detail page
    next_url = request.args.get('next', url_for('director.director_detail', id=director.id))
    return redirect(next_url)
