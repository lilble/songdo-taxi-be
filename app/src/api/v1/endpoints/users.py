from fastapi import APIRouter, HTTPException, Response, Depends
from pydantic import BaseModel, Field

from src.core.database import supabase
from src.core.auth import get_current_user_soft


class SignupRequest(BaseModel):
    email: str = Field(..., description="이메일")
    password: str = Field(..., description="비밀번호")
    last_name: str = Field(..., description="성")
    first_name: str = Field(..., description="이름")
    nick_name: str = Field(..., description="별명")


class LoginRequest(BaseModel):
    email: str = Field(..., description="이메일")
    password: str = Field(..., description="비밀번호")


class LoginResponse(BaseModel):
    access_token: str = Field(..., description="Access Token")


router = APIRouter()


@router.get(path="/")
async def get_user(user=Depends(get_current_user_soft)):
    """현재 로그인 된 유저정보 가져오기"""
    try:
        return user
    except:
        return None


@router.post(path="/signup")
async def sign_up(data: SignupRequest):
    """회원가입"""
    try:
        response = supabase.auth.sign_up(
            {
                "email": data.email,
                "password": data.password,
                "options": {
                    "data": {
                        "last_name": data.last_name,
                        "first_name": data.first_name,
                        "nick_name": data.nick_name,
                    },
                    "email_redirect_to": "http://localhost:3000/home",
                },
            }
        )
        return response
    except Exception as e:
        raise HTTPException(500, detail=f"Failed to create user: {e}")


@router.post(path="/login", response_model=LoginResponse)
async def login(data: LoginRequest, response: Response):
    """로그인"""
    try:
        supabase_response = supabase.auth.sign_in_with_password(
            {"email": data.email, "password": data.password}
        )

        response.set_cookie(
            key="refresh_token",
            value=supabase_response.session.refresh_token,
            httponly=True,
            path="/",
            samesite="lax",  # 로컬 http라면 Lax 권장
            secure=False,
        )

        return LoginResponse(
            access_token=supabase_response.session.access_token,
        )
    except Exception as e:
        raise HTTPException(500, detail=f"Failed to log in: {e}")


@router.post(path="/logout")
async def logout(response: Response):
    """로그아웃"""
    response.delete_cookie(key="refresh_token", path="/")
    return {"message": "Successfully deleted refresh_token cookie"}
