from app import create_app, db
from app.models import Movie, Actor, Genre, Studio, Settings

app = create_app()

@app.context_processor
def utility_processor():
    """Add utility functions to the template context"""
    from datetime import datetime
    
    return {
        'now': datetime.now()
    }

@app.shell_context_processor
def make_shell_context():
    """Configure Flask shell context"""
    return {
        'db': db, 
        'Movie': Movie, 
        'Actor': Actor, 
        'Genre': Genre, 
        'Studio': Studio,
        'Settings': Settings
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
