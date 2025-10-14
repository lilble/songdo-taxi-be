from typing import Optional
from fastapi import Depends, HTTPException, Cookie
from fastapi.security import OAuth2PasswordBearer

from src.core.database import supabase

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"/api/v1/users/login")
oauth2_scheme_optional = OAuth2PasswordBearer(
    tokenUrl="/api/v1/users/login", auto_error=False
)


# 꼭 로그인 된 상태여야 함
def get_current_user_strict(
    access_token: str = Depends(oauth2_scheme),
    refresh_token: Optional[str] = Cookie(default=None, alias="refresh_token"),
):
    try:
        user = supabase.auth.get_user(access_token)
        return user
    except Exception as e:
        if not refresh_token:
            raise HTTPException(401, detail="No refresh token")
        try:
            response = supabase.auth.refresh_session(refresh_token)
            return response
        except Exception:
            raise HTTPException(401, detail=f"Failed to get user")


# 현재 로그인되어있나 체크만
def get_current_user_soft(
    access_token: str | None = Depends(oauth2_scheme_optional),
    refresh_token: Optional[str] = Cookie(default=None, alias="refresh_token"),
):
    try:
        response = supabase.auth.get_user(access_token)
        print("Got user with access token")
        return response.user.user_metadata
    except Exception as e:
        if not refresh_token:
            return None
        try:
            response = supabase.auth.refresh_session(refresh_token)
            print("Got user with refresh token")
            return response.user.user_metadata
        except Exception:
            return None
