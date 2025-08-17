from flask import Blueprint, render_template, request, abort, redirect, url_for, jsonify
from app.models import Actor, Settings
from app import db
from datetime import datetime

bp = Blueprint('actor', __name__, url_prefix='/actors')

@bp.route('/')
def list_actors():
    """List all actors in the collection"""
    page = request.args.get('page', 1, type=int)
    per_page = 24  # Number of actors per page
    show_favorites = request.args.get('favorites', 'false') == 'true'
    
    query = Actor.query
    if show_favorites:
        query = query.filter_by(is_favorite=True)
    
    actors = query.order_by(Actor.name).paginate(page=page, per_page=per_page)
    total_count = query.count()
    theme = Settings.get_setting('theme', 'light')
    
    return render_template(
        'actors/list.html', 
        actors=actors,
        total_count=total_count,
        theme=theme,
        show_favorites=show_favorites,
        title="Favorite Actors" if show_favorites else "All Actors"
    )

@bp.route('/<int:id>')
def actor_detail(id):
    """View details for a specific actor"""
    actor = Actor.query.get_or_404(id)
    theme = Settings.get_setting('theme', 'light')
    
    # Get TMDB IDs of all movies in collection
    from app.models import Movie
    collection_movie_tmdb_ids = set(m.tmdb_id for m in Movie.query.filter(Movie.tmdb_id.isnot(None)))
    
    # Get today's date for age calculation
    today = datetime.now()
    
    return render_template(
        'actors/detail.html',
        actor=actor,
        theme=theme,
        collection_movie_tmdb_ids=collection_movie_tmdb_ids,
        title=actor.name,
        today=today
    )

@bp.route('/<int:id>/toggle-favorite', methods=['POST'])
def toggle_favorite(id):
    """Toggle favorite status for an actor"""
    actor = Actor.query.get_or_404(id)
    actor.is_favorite = not actor.is_favorite
    db.session.commit()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'is_favorite': actor.is_favorite,
            'id': actor.id
        })
    
    # Get the next parameter or default to the actor detail page
    next_url = request.args.get('next', url_for('actor.actor_detail', id=actor.id))
    return redirect(next_url)
