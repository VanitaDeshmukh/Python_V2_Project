import hashlib
import os
import re


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100_000)
    return salt.hex() + pwd_hash.hex()


def verify_password(password: str, stored_hash: str) -> bool:
    salt = bytes.fromhex(stored_hash[:32])
    stored_pwd_hash = bytes.fromhex(stored_hash[32:])
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100_000)
    return pwd_hash == stored_pwd_hash


def is_valid_password(password: str) -> bool:
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'\d', password):
        return False
    return True

