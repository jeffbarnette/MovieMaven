from app import db
from datetime import datetime

class Movie(db.Model):
    """Movie model representing a film in the collection"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    original_title = db.Column(db.String(255))
    tagline = db.Column(db.Text)
    release_date = db.Column(db.DateTime)
    certificate = db.Column(db.String(20))
    director = db.Column(db.String(255))
    homepage = db.Column(db.String(255))
    overview = db.Column(db.Text)
    budget = db.Column(db.BigInteger)
    imdb_id = db.Column(db.String(20), unique=True)
    duration = db.Column(db.Integer)  # in minutes
    tmdb_rating = db.Column(db.Float)
    tmdb_votes = db.Column(db.Integer)
    review = db.Column(db.Text)
    review_date = db.Column(db.DateTime)
    poster_path = db.Column(db.String(255))
    backdrop_path = db.Column(db.String(255))
    catalog_date = db.Column(db.DateTime, default=datetime.utcnow)
    tmdb_id = db.Column(db.Integer)
    
    # Relationships
    actors = db.relationship(
        'Actor', 
        secondary='movie_actor',
        lazy='dynamic',
        backref=db.backref('movies', lazy='dynamic')
    )
    
    genres = db.relationship(
        'Genre',
        secondary='movie_genre',
        lazy='dynamic',
        backref=db.backref('movies', lazy='dynamic')
    )
    
    studios = db.relationship(
        'Studio',
        secondary='movie_studio',
        lazy='dynamic',
        backref=db.backref('movies', lazy='dynamic')
    )
    
    directors = db.relationship(
        'Director',
        secondary='movie_director',
        lazy='dynamic',
        backref=db.backref('movies', lazy='dynamic')
    )
    
    def __repr__(self):
        return f'<Movie {self.title}>'
