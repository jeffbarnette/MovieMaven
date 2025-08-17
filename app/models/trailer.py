from app import db
from datetime import datetime

class Trailer(db.Model):
    """Trailer model representing video trailers for movies"""
    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey('movie.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(255))
    site = db.Column(db.String(50))  # YouTube, Vimeo, etc.
    key = db.Column(db.String(50), nullable=False)  # Video identifier/key
    type = db.Column(db.String(50))  # Trailer, Teaser, Clip, etc.
    official = db.Column(db.Boolean, default=True)
    size = db.Column(db.Integer)  # 360, 480, 720, 1080, etc.
    added_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship back to movie
    movie = db.relationship('Movie', backref=db.backref('trailers', lazy='dynamic', cascade='all, delete-orphan'))
    
    def __repr__(self):
        return f'<Trailer {self.name} for Movie ID {self.movie_id}>'
