import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.domain.security import hash_password, verify_password
from app.models import AuthSession, User

SESSION_COOKIE = "sigla_session"
SESSION_DAYS = 7
TOKEN_BYTES = 32


class EmailAlreadyUsedError(Exception):
    def __init__(self, email: str) -> None:
        super().__init__(f"Já existe um usuário com o e-mail {email}.")
        self.email = email


class SetupAlreadyCompletedError(Exception):
    def __init__(self) -> None:
        super().__init__("A conta do SIGLA já foi criada.")


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def has_users(session: Session) -> bool:
    return bool(session.scalar(select(func.count()).select_from(User)))


def create_user(
    session: Session,
    *,
    name: str,
    email: str,
    password: str,
) -> User:
    normalized = email.strip().lower()
    if session.scalar(select(User).where(User.email == normalized)):
        raise EmailAlreadyUsedError(normalized)

    user = User(
        name=name.strip(),
        email=normalized,
        password_hash=hash_password(password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def register_first_user(
    session: Session,
    *,
    name: str,
    email: str,
    password: str,
) -> User:
    if has_users(session):
        raise SetupAlreadyCompletedError()
    return create_user(session, name=name, email=email, password=password)


def reset_account(session: Session) -> None:
    session.execute(delete(AuthSession))
    session.execute(delete(User))
    session.commit()


def authenticate(session: Session, email: str, password: str) -> User | None:
    user = session.scalar(select(User).where(User.email == email.strip().lower()))
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_session(session: Session, user: User, now: datetime | None = None) -> str:
    token = secrets.token_urlsafe(TOKEN_BYTES)
    moment = now or datetime.now(UTC)
    session.add(
        AuthSession(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=moment + timedelta(days=SESSION_DAYS),
        )
    )
    session.commit()
    return token


def resolve_session(session: Session, token: str, now: datetime | None = None) -> User | None:
    record = session.scalar(
        select(AuthSession).where(AuthSession.token_hash == hash_token(token))
    )
    if record is None:
        return None

    moment = now or datetime.now(UTC)
    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= moment:
        session.delete(record)
        session.commit()
        return None

    user = session.get(User, record.user_id)
    if user is None or not user.is_active:
        return None
    return user


def revoke_session(session: Session, token: str) -> None:
    record = session.scalar(
        select(AuthSession).where(AuthSession.token_hash == hash_token(token))
    )
    if record is None:
        return
    session.delete(record)
    session.commit()
