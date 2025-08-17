from datetime import datetime
from flask import session

# Settings passcode timeout in seconds (15 minutes)
SETTINGS_PASSCODE_TIMEOUT = 15 * 60

def verify_settings_passcode():
    """Mark the settings passcode as verified with current timestamp"""
    session['settings_passcode_verified_at'] = datetime.now().timestamp()

def is_settings_passcode_valid():
    """Check if the settings passcode is verified and not expired"""
    verified_at = session.get('settings_passcode_verified_at')
    if verified_at:
        elapsed = datetime.now().timestamp() - verified_at
        return elapsed < SETTINGS_PASSCODE_TIMEOUT
    return False

def clear_settings_passcode():
    """Clear the settings passcode verification"""
    if 'settings_passcode_verified_at' in session:
        session.pop('settings_passcode_verified_at')
