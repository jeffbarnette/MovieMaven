import hashlib
import os

def hash_passcode(passcode):
    """
    Hash a passcode using SHA-256 with a salt
    
    Args:
        passcode (str): The plain text passcode to hash
        
    Returns:
        tuple: (salt, hashed_passcode) where salt is a hex string and hashed_passcode is a hex string
    """
    # Generate a random salt (16 bytes converted to 32 hex characters)
    salt = os.urandom(16).hex()
    
    # Combine the salt and passcode and hash with SHA-256
    hashed = hashlib.sha256((salt + passcode).encode()).hexdigest()
    
    # Return the salt and hash
    return salt, hashed

def verify_passcode(passcode, salt, stored_hash):
    """
    Verify a passcode against a stored hash
    
    Args:
        passcode (str): The plain text passcode to verify
        salt (str): The salt used in the original hash
        stored_hash (str): The stored hash to compare against
        
    Returns:
        bool: True if the passcode is correct, False otherwise
    """
    # Combine the salt and provided passcode and hash with SHA-256
    computed_hash = hashlib.sha256((salt + passcode).encode()).hexdigest()
    
    # Compare the computed hash to the stored hash
    return computed_hash == stored_hash
