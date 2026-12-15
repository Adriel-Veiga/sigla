from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import User
from app.services.auth import SESSION_COOKIE, resolve_session

SESSION_INVALID = "Sessão inválida ou expirada."


def get_current_user(
    request: Request,
    session: Session = Depends(get_session),
) -> User:
    token = request.cookies.get(SESSION_COOKIE)
    user = resolve_session(session, token) if token else None
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=SESSION_INVALID,
        )
    return user
