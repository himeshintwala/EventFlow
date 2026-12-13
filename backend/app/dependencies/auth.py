import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ..db import connection
from ..utils.security import public_user

bearer = HTTPBearer(auto_error=False)


def current_user(request: Request, auth: HTTPAuthorizationCredentials | None = Depends(bearer)):
    """Validate the token and reload the current user so role changes take effect."""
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
