from app import db

class Studio(db.Model):
    """Studio model representing a film production company"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    tmdb_id = db.Column(db.Integer, unique=True)
    logo_path = db.Column(db.String(255))
    origin_country = db.Column(db.String(10))
    
    def __repr__(self):
        return f'<Studio {self.name}>'
