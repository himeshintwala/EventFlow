import hashlib
import hmac
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .db import connection

router = APIRouter(prefix='/api/auth', tags=['Authentication'])
bearer = HTTPBearer(auto_error=False)


class Credentials(BaseModel):
    model_config = ConfigDict(extra='forbid')
    email: str = Field(max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator('email')
    @classmethod
    def valid_email(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', value):
            raise ValueError('Enter a valid email address')
        return value


class Registration(Credentials):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=False)
    name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)

    @field_validator('name')
    @classmethod
    def valid_name(cls, value):
        if not value.strip():
            raise ValueError('Name is required')
        return value.strip()


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return salt + ':' + digest.hex()


def verify_password(password, stored):
    return hmac.compare_digest(hash_password(password, stored.split(':')[0]), stored)


def public_user(user):
    return {key: user[key] for key in ('id', 'name', 'email', 'role')}


def add_user(path, name, email, password, role='USER'):
    hashed = hash_password(password)
    try:
        with connection(path, write=True) as db:
            cursor = db.execute('INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)',
                                (name, email.lower(), hashed, role))
            return public_user(db.execute('SELECT * FROM users WHERE id=?', (cursor.lastrowid,)).fetchone())
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, 'Email already registered') from exc


@router.post('/register', status_code=201)
def register(data: Registration, request: Request):
    return add_user(request.app.state.database_path, data.name, data.email, data.password)


@router.post('/login')
def login(data: Credentials, request: Request):
    with connection(request.app.state.database_path) as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (data.email,)).fetchone()
    if not user or not verify_password(data.password, user['password_hash']):
        raise HTTPException(401, 'Invalid email or password')
    token = jwt.encode({'sub': str(user['id']), 'exp': datetime.now(timezone.utc) + timedelta(hours=2)},
                       request.app.state.secret, algorithm='HS256')
    return {'token': token, 'user': public_user(user)}


def current_user(request: Request, auth: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if auth is None:
        raise HTTPException(401, 'Authentication required')
    try:
        payload = jwt.decode(auth.credentials, request.app.state.secret, algorithms=['HS256'],
                             options={'require': ['sub', 'exp']})
        user_id = int(payload['sub'])
    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:
        raise HTTPException(401, 'Invalid or expired token') from exc
    with connection(request.app.state.database_path) as db:
        user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
    if user is None:
        raise HTTPException(401, 'User not found')
    return public_user(user)


def admin_user(user=Depends(current_user)):
    if user['role'] != 'ADMIN':
        raise HTTPException(403, 'Administrator access required')
    return user
