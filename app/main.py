from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from src.api.v1.routers import api_router

app = FastAPI()

origins = [  # 허용할 오리진 목록
    "http://localhost:5173",  # 프론트가 도는 오리진(React dev 서버)
]

app.add_middleware(  # CORS 미들웨어 추가
    CORSMiddleware,  # Starlette CORS 사용
    allow_origins=origins,  # 허용 오리진 지정
    allow_credentials=True,  # 쿠키/인증 헤더 허용
    allow_methods=["*"],  # 모든 메서드(GET, POST, PUT, DELETE, OPTIONS 등) 허용
    allow_headers=["*"],  # 모든 헤더 허용
)


app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return JSONResponse(
        content={
            "message": "welcome to Songdo TAXI API!",
            "version": 0,
            "docs_url": "/docs",
        }
    )
