import click
from flask import current_app
from flask.cli import with_appcontext
from app.models import Movie
from app.utils.fix_movie_data import fix_movie_tmdb_data, fix_all_movies

@click.group()
def movies():
    """MovieMaven movie management commands."""
    pass

@movies.command("list")
@with_appcontext
def list_movies():
    """List all movies in the database."""
    movies = Movie.query.order_by(Movie.title).all()
    if not movies:
        click.echo("No movies found in the database.")
        return
    
    click.echo(f"Found {len(movies)} movies:")
    for movie in movies:
        release_year = movie.release_date.year if movie.release_date else "Unknown"
        click.echo(f"ID: {movie.id} | {movie.title} ({release_year}) | IMDB: {movie.imdb_id} | TMDB: {movie.tmdb_id}")

@movies.command("fix")
@click.argument("movie_id", type=int)
@click.option("--force", is_flag=True, help="Force update even if IMDB ID matches")
@with_appcontext
def fix_movie(movie_id, force):
    """Fix a movie's TMDB data by re-matching it with the correct TMDB movie."""
    movie = Movie.query.get(movie_id)
    if not movie:
        click.echo(f"Movie with ID {movie_id} not found.")
        return
    
    click.echo(f"Attempting to fix movie: {movie.title} (ID: {movie_id})")
    
    result = fix_movie_tmdb_data(movie_id, force)
    if result:
        click.echo(f"Successfully fixed movie data for: {movie.title}")
    else:
        click.echo(f"Failed to fix movie data for: {movie.title}")

@movies.command("fix-all")
@click.option("--force", is_flag=True, help="Force update all movies regardless of current status")
@with_appcontext
def fix_all(force):
    """Scan all movies in the database and attempt to fix their TMDB data."""
    click.echo('Starting to fix all movies...')
    
    # Define a callback function for progress reporting
    def report_progress(current, total, title, status):
        percent = (current / total) * 100
        click.echo(f'[{current}/{total}] ({percent:.1f}%) Movie: "{title}" - Status: {status}')
    
    try:
        results = fix_all_movies(progress_callback=report_progress, force=force)
        
        # Display summary
        click.echo('\n' + '-' * 50)
        click.echo('MOVIE FIX OPERATION SUMMARY:')
        click.echo('-' * 50)
        click.echo(f"Total movies processed: {results['total']}")
        click.echo(f"Successfully fixed: {results['success']}")
        click.echo(f"Failed to fix: {results['failure']}")
        click.echo(f"Skipped: {results['skipped']}")
        click.echo('-' * 50)
        
        # Display failures if any
        if results['failure'] > 0:
            click.echo('\nFAILED MOVIES:')
            for title, movie_id, error in results['failures']:
                click.echo(f"  - {title} (ID: {movie_id}): {error}")
        
        # Display skipped if any
        if results['skipped'] > 0:
            click.echo('\nSKIPPED MOVIES:')
            for title, movie_id, reason in results['skipped']:
                click.echo(f"  - {title} (ID: {movie_id}): {reason}")
                
    except Exception as e:
        click.echo(f'Error fixing movies: {str(e)}')
        current_app.logger.error(f'Error in fix_all command: {str(e)}')

@movies.command("find-by-title")
@click.argument("title", type=str)
@with_appcontext
def find_by_title(title):
    """Find movies by title (case insensitive, partial match)."""
    movies = Movie.query.filter(Movie.title.ilike(f"%{title}%")).order_by(Movie.title).all()
    
    if not movies:
        click.echo(f"No movies found matching title: {title}")
        return
    
    click.echo(f"Found {len(movies)} movies matching '{title}':")
    for movie in movies:
        release_year = movie.release_date.year if movie.release_date else "Unknown"
        click.echo(f"ID: {movie.id} | {movie.title} ({release_year}) | IMDB: {movie.imdb_id} | TMDB: {movie.tmdb_id}")

@movies.command("find-by-imdb")
@click.argument("imdb_id", type=str)
@with_appcontext
def find_by_imdb(imdb_id):
    """Find a movie by its IMDB ID."""
    movie = Movie.query.filter_by(imdb_id=imdb_id).first()
    
    if not movie:
        click.echo(f"No movie found with IMDB ID: {imdb_id}")
        return
    
    release_year = movie.release_date.year if movie.release_date else "Unknown"
    click.echo(f"ID: {movie.id} | {movie.title} ({release_year}) | IMDB: {movie.imdb_id} | TMDB: {movie.tmdb_id}")
