from app import db

class Genre(db.Model):
    """Genre model representing a film genre category"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    tmdb_id = db.Column(db.Integer, unique=True)
    
    def __repr__(self):
        return f'<Genre {self.name}>'
