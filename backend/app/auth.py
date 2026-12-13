import sqlite3
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, HTTPException, Request

from .db import connection
from .schemas.auth import Credentials, Registration
from .utils.security import hash_password, public_user, verify_password

router = APIRouter(prefix='/api/auth', tags=['Authentication'])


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
