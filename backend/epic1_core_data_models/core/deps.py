from fastapi import Header, Depends, HTTPException, status
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.security import decode_token
from epic1_core_data_models.core.exceptions import Unauthorized
from epic1_core_data_models.models.user import User


def get_current_user(
    authorization: str | None = Header(None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise Unauthorized("Missing or invalid authorization header")

    token = authorization[7:]
    try:
        payload = decode_token(token)
    except Exception:
        raise Unauthorized("Invalid or expired token")

    if payload.get("type") != "access":
        raise Unauthorized("Invalid token type")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise Unauthorized("User not found or inactive")

    return user
