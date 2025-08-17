import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()

def create_app(test_config=None):
    """Create and configure the Flask application"""
    app = Flask(__name__, instance_relative_config=True)
    
    # Configure the app
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY', 'dev'),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            'DATABASE_URL', 'sqlite:///' + os.path.join(app.instance_path, 'moviemaven.sqlite')
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        TMDB_API_KEY=os.environ.get('TMDB_API_KEY')
    )
    
    if test_config is not None:
        app.config.from_mapping(test_config)
        
    # Ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass
        
    # Initialize database with app
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Register blueprints
    from app.routes import main_bp, movie_bp, actor_bp, director_bp, genre_bp, studio_bp, settings_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(movie_bp)
    app.register_blueprint(actor_bp)
    app.register_blueprint(director_bp)
    app.register_blueprint(genre_bp)
    app.register_blueprint(studio_bp)
    app.register_blueprint(settings_bp)
    
    # Register CLI commands
    from app.utils import register_commands
    register_commands(app)
    
    # Register custom template filters
    from app.filters import register_filters
    register_filters(app)
    
    return app
