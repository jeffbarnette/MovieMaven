def register_commands(app):
    """Register CLI commands with the Flask app"""
    
    @app.cli.command('init-db')
    def init_db_command():
        """Initialize the database."""
        from app import db
        from app.models import Settings
        
        # Create all tables
        db.create_all()
        
        # Set default settings
        if not Settings.query.filter_by(key='theme').first():
            theme_setting = Settings(key='theme', value='dark')
            db.session.add(theme_setting)
            db.session.commit()
            app.logger.info('Set default theme to dark mode.')
        
        app.logger.info('Initialized the database.')
    
    # Register movie management commands
    from app.cli.movie_commands import movies
    app.cli.add_command(movies)
