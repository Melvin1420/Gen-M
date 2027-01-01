from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from gen_m.api.dependencies import ActiveUser, DatabaseSession
from gen_m.core.security import create_access_token, get_password_hash, verify_password
from gen_m.models.user import User
from gen_m.schemas.token import Token
from gen_m.schemas.user import PasswordChange
from gen_m.services.rate_limit import (
    clear_failures,
    normalize_email,
    record_failure,
    seconds_until_unlocked,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(
    request: Request,
    db: DatabaseSession,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    # Throttle per email + client address, so a stranger cannot lock someone
    # else's account from a different machine.
    email_key = normalize_email(form_data.username)
    ip_address = request.client.host if request.client else "unknown"

    retry_after = seconds_until_unlocked(db, email_key, ip_address)
    if retry_after:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    user = db.execute(select(User).where(User.email == form_data.username)).scalar_one_or_none()

    if user is None or not verify_password(form_data.password, user.hashed_password):
        # Unknown emails are counted too, so the limiter reveals nothing.
        record_failure(db, email_key, ip_address)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    clear_failures(db, email_key, ip_address)
    # Checked after the password, so only the account owner learns it is disabled.
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is deactivated. Contact your administrator.",
        )
    access_token = create_access_token(subject=user.id, token_version=user.token_version)
    return Token(access_token=access_token)


@router.get("/me")
def read_current_user(current_user: ActiveUser):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "is_active": current_user.is_active,
    }


@router.post("/password", response_model=Token)
def change_password(
    request: Request,
    payload: PasswordChange,
    db: DatabaseSession,
    current_user: ActiveUser,
) -> Token:
    # Shares the login limiter, so a stolen session cannot guess the password freely.
    email_key = normalize_email(current_user.email)
    ip_address = request.client.host if request.client else "unknown"
    if seconds_until_unlocked(db, email_key, ip_address):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed attempts. Please try again later.",
        )

    # 400 rather than 401: the session is fine, only the typed password is wrong.
    if not verify_password(payload.current_password, current_user.hashed_password):
        record_failure(db, email_key, ip_address)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect"
        )
    if payload.new_password == payload.current_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The new password must be different from the current one",
        )

    current_user.hashed_password = get_password_hash(payload.new_password)
    current_user.token_version += 1  # retires every token issued before now
    db.commit()
    clear_failures(db, email_key, ip_address)
    # This session gets a fresh token so the person who made the change stays signed in.
    token = create_access_token(subject=current_user.id, token_version=current_user.token_version)
    return Token(access_token=token)
