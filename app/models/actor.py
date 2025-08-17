from app import db

class Actor(db.Model):
    """Actor model representing a performer in films"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    tmdb_id = db.Column(db.Integer, unique=True)
    profile_path = db.Column(db.String(255))
    biography = db.Column(db.Text)
    birthday = db.Column(db.DateTime)
    deathday = db.Column(db.DateTime)
    place_of_birth = db.Column(db.String(255))
    popularity = db.Column(db.Float)
    gender = db.Column(db.Integer)
    filmography = db.Column(db.JSON)  # JSON structure for complete filmography from TMDB
    is_favorite = db.Column(db.Boolean, default=False)  # New field for favorite actors
    
    def __repr__(self):
        return f'<Actor {self.name}>'
