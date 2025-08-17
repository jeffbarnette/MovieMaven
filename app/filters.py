"""
Custom template filters for MovieMaven application.
"""

def format_number(value):
    """Format a number with comma as thousands separator"""
    return f"{value:,}" if value is not None else "0"

def register_filters(app):
    """Register all custom filters with the Flask app"""
    app.jinja_env.filters['format_number'] = format_number
