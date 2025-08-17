import os
import pandas as pd
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify, send_file, after_this_request, session
from werkzeug.utils import secure_filename
from app import db
from app.models import Settings, Movie, Actor, Genre, Studio
from app.utils.backup import create_backup_zip
from app.utils.restore import restore_from_backup
from app.utils.tmdb import get_movie_details, get_actor_details, get_studio_details, get_genres
from app.utils.password import hash_passcode, verify_passcode
from app.utils.session import verify_settings_passcode, is_settings_passcode_valid, clear_settings_passcode

bp = Blueprint('settings', __name__, url_prefix='/settings')

@bp.route('/')
def index():
    """Settings page"""
    # Check if settings are password protected
    use_passcode = Settings.get_setting('use_passcode', 'false')
    
    # Get current theme setting
    theme = Settings.get_setting('theme', 'dark')
    
    if use_passcode == 'true' and not is_settings_passcode_valid():
        return render_template('settings/locked.html', title='Settings | MovieMaven', theme=theme)
    
    # Get user and MPAA rating visibility settings
    show_user_rating = Settings.get_setting('show_user_rating', 'true')
    show_mpaa_rating = Settings.get_setting('show_mpaa_rating', 'true')
    
    return render_template(
        'settings/index.html', 
        title='Settings | MovieMaven',
        theme=theme,
        use_passcode=use_passcode == 'true',
        show_user_rating=show_user_rating,
        show_mpaa_rating=show_mpaa_rating
    )

@bp.route('/theme', methods=['POST'])
def update_theme():
    """Update theme setting"""
    theme = request.form.get('theme', 'light')
    Settings.set_setting('theme', theme)
    
    # If AJAX request, return JSON response
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'theme': theme})
    
    # Otherwise redirect back to the settings page
    return redirect(url_for('settings.index'))

@bp.route('/show-user-rating', methods=['POST'])
def toggle_user_rating():
    """Toggle visibility of user ratings on movie cards"""
    show = request.form.get('show') == 'true'
    Settings.set_setting('show_user_rating', 'true' if show else 'false')
    
    # Return JSON response
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'show': show})
    
    return redirect(url_for('settings.index'))

@bp.route('/show-mpaa-rating', methods=['POST'])
def toggle_mpaa_rating():
    """Toggle visibility of MPAA ratings on movie cards"""
    show = request.form.get('show') == 'true'
    Settings.set_setting('show_mpaa_rating', 'true' if show else 'false')
    
    # Return JSON response
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'show': show})
    
    return redirect(url_for('settings.index'))

@bp.route('/verify-passcode', methods=['POST'])
def verify_passcode_route():
    """Verify the entered passcode"""
    entered_passcode = request.form.get('passcode')
    
    # Get the stored passcode data
    stored_passcode_data = Settings.get_setting('passcode_data')
    
    if not stored_passcode_data:
        return jsonify({'success': False, 'message': 'No passcode has been set'})
    
    try:
        # Parse the stored passcode data (salt and hash)
        passcode_data = json.loads(stored_passcode_data)
        salt = passcode_data.get('salt')
        stored_hash = passcode_data.get('hash')
        
        # Verify the passcode
        if verify_passcode(entered_passcode, salt, stored_hash):
            # Mark the session as verified with timestamp
            verify_settings_passcode()
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'Incorrect passcode'})
    except Exception as e:
        current_app.logger.error(f"Passcode verification error: {str(e)}")
        return jsonify({'success': False, 'message': 'Error verifying passcode'})

@bp.route('/toggle-passcode', methods=['POST'])
def toggle_passcode():
    """Enable or disable passcode protection"""
    enable = request.form.get('enable') == 'true'
    
    if enable:
        # Enable passcode protection
        new_passcode = request.form.get('passcode')
        if not new_passcode or len(new_passcode) != 6 or not new_passcode.isdigit():
            return jsonify({'success': False, 'message': 'Invalid passcode format'})
            
        # Hash the passcode
        salt, hashed = hash_passcode(new_passcode)
        
        # Store the salt and hash
        passcode_data = json.dumps({
            'salt': salt,
            'hash': hashed
        })
        
        # Update settings
        Settings.set_setting('passcode_data', passcode_data)
        Settings.set_setting('use_passcode', 'true')
        
        # Mark the session as verified with timestamp
        verify_settings_passcode()
        
        return jsonify({'success': True})
    else:
        # Disable passcode protection
        Settings.set_setting('use_passcode', 'false')
        Settings.set_setting('passcode_data', '')
        
        # Clear session verification
        clear_settings_passcode()
        
        return jsonify({'success': True})

@bp.route('/logout', methods=['POST'])
def logout():
    """Log out by clearing the passcode verification"""
    clear_settings_passcode()
    return redirect(url_for('settings.index'))

@bp.route('/import', methods=['POST'])
def import_data():
    """Import data from CSV or backup ZIP"""
    import_type = request.form.get('import_type', 'source_data')
    
    # Create upload directory if it doesn't exist
    upload_dir = os.path.join(current_app.instance_path, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    if import_type == 'source_data':
        # Source CSV import (original functionality)
        if 'csv_file' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('settings.index'))
        
        csv_file = request.files['csv_file']
        if csv_file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('settings.index'))
        
        if csv_file and '.' in csv_file.filename and csv_file.filename.rsplit('.', 1)[1].lower() == 'csv':
            # Secure the filename to prevent directory traversal attacks
            filename = secure_filename(csv_file.filename)
            filepath = os.path.join(upload_dir, filename)
            csv_file.save(filepath)
            
            # Import the data
            try:
                from app.utils.import_csv import import_movie_collection
                count = import_movie_collection(filepath)
                flash(f'Successfully imported {count} movies from {filename}', 'success')
            except Exception as e:
                flash(f'Error importing data: {str(e)}', 'error')
                current_app.logger.error(f"Import error: {str(e)}")
        else:
            flash('Invalid file type. Please upload a CSV file.', 'error')
    
    elif import_type == 'backup':
        # MovieMaven Backup ZIP import
        if 'zip_file' not in request.files:
            flash('No backup file selected', 'error')
            return redirect(url_for('settings.index'))
        
        zip_file = request.files['zip_file']
        if zip_file.filename == '':
            flash('No backup file selected', 'error')
            return redirect(url_for('settings.index'))
        
        if zip_file and '.' in zip_file.filename and zip_file.filename.rsplit('.', 1)[1].lower() == 'zip':
            # Secure the filename and save
            filename = secure_filename(zip_file.filename)
            filepath = os.path.join(upload_dir, filename)
            zip_file.save(filepath)
            
            # Restore from backup
            try:
                result = restore_from_backup(filepath)
                if result['success']:
                    stats = result['stats']
                    flash(f'Backup restored successfully! Imported: {stats["movies"]} movies, '
                          f'{stats["actors"]} actors, {stats["genres"]} genres, '
                          f'{stats["studios"]} studios, {stats["settings"]} settings', 'success')
                else:
                    flash(f'Error restoring backup: {result["message"]}', 'error')
            except Exception as e:
                flash(f'Error restoring backup: {str(e)}', 'error')
                current_app.logger.error(f"Restore error: {str(e)}")
        else:
            flash('Invalid file type. Please upload a ZIP file.', 'error')
    
    return redirect(url_for('settings.index'))

@bp.route('/export')
def export_data():
    """Export data to CSV and download the file"""
    from app.utils.export_csv import export_movie_collection
    csv_path = export_movie_collection()
    
    # Get just the filename from the path
    filename = os.path.basename(csv_path)
    
    # Register a function to clean up the file after the request
    @after_this_request
    def cleanup(response):
        try:
            os.remove(csv_path)
        except Exception as e:
            current_app.logger.error(f"Error removing temp file: {str(e)}")
        return response
    
    # Return the file as an attachment (forces download)
    return send_file(csv_path, as_attachment=True, download_name=filename,
                    mimetype='text/csv')

@bp.route('/backup')
def backup_data():
    """Create and download a full backup of all database tables"""
    # Create backup ZIP file with all tables
    zip_path = create_backup_zip()
    
    # Get just the filename from the path
    filename = os.path.basename(zip_path)
    
    # Register a function to clean up the file after the request
    @after_this_request
    def cleanup(response):
        try:
            os.remove(zip_path)
        except Exception as e:
            current_app.logger.error(f"Error removing temp file: {str(e)}")
        return response
    
    # Return the file as an attachment (forces download)
    return send_file(zip_path, as_attachment=True, download_name=filename,
                    mimetype='application/zip')

# Reset database
@bp.route('/reset', methods=['POST'])
def reset_database():
    """Reset the entire database"""
    try:
        # Delete all data from tables
        db.session.query(Movie).delete()
        db.session.query(Actor).delete()
        db.session.query(Genre).delete()
        db.session.query(Studio).delete()
        
        # Delete all settings except keep the theme and passcode settings
        current_theme = Settings.get_setting('theme', 'dark')
        use_passcode = Settings.get_setting('use_passcode', 'false')
        passcode_data = Settings.get_setting('passcode_data', '')
        
        db.session.query(Settings).delete()
        
        # Commit the changes
        db.session.commit()
        
        # Restore the theme and passcode settings
        Settings.set_setting('theme', current_theme)
        if use_passcode == 'true' and passcode_data:
            Settings.set_setting('use_passcode', use_passcode)
            Settings.set_setting('passcode_data', passcode_data)
        
        flash('Database has been reset successfully. All data has been erased.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error resetting database: {str(e)}', 'error')
    
    return redirect(url_for('settings.index'))
