from app import db

# Association table for movies and actors (many-to-many)
movie_actor = db.Table(
    'movie_actor',
    db.Column('movie_id', db.Integer, db.ForeignKey('movie.id'), primary_key=True),
    db.Column('actor_id', db.Integer, db.ForeignKey('actor.id'), primary_key=True)
)

# Association table for movies and genres (many-to-many)
movie_genre = db.Table(
    'movie_genre',
    db.Column('movie_id', db.Integer, db.ForeignKey('movie.id'), primary_key=True),
    db.Column('genre_id', db.Integer, db.ForeignKey('genre.id'), primary_key=True)
)

# Association table for movies and studios (many-to-many)
movie_studio = db.Table(
    'movie_studio',
    db.Column('movie_id', db.Integer, db.ForeignKey('movie.id'), primary_key=True),
    db.Column('studio_id', db.Integer, db.ForeignKey('studio.id'), primary_key=True)
)

# Association table for movies and directors (many-to-many)
movie_director = db.Table(
    'movie_director',
    db.Column('movie_id', db.Integer, db.ForeignKey('movie.id'), primary_key=True),
    db.Column('director_id', db.Integer, db.ForeignKey('director.id'), primary_key=True)
)
