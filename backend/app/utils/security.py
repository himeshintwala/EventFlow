import hashlib
import hmac
import secrets


def hash_password(password, salt=None):
    """Store the random salt alongside the scrypt digest for later verification."""
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return salt + ':' + digest.hex()


def verify_password(password, stored):
    return hmac.compare_digest(hash_password(password, stored.split(':')[0]), stored)


def public_user(user):
    """Allowlist the public fields; never expose a database password hash."""
    return {key: user[key] for key in ('id', 'name', 'email', 'role')}
