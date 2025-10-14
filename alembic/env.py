from logging.config import fileConfig  # 로깅 설정을 불러오기 위한 모듈
from sqlalchemy import engine_from_config  # 설정으로부터 엔진을 생성하는 함수
from sqlalchemy import pool  # 커넥션 풀 관련 모듈
from alembic import context  # Alembic 컨텍스트(마이그레이션 실행 환경)
import os  # 환경변수 읽기 위해 사용
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode  # URL 정규화에 사용

from app.src.core.database import Base  # SQLAlchemy Base (메타데이터 포함)
from app.src.models.room import (
    Room,
)  # 모델 import하여 자동 비교(autogenerate) 대상에 포함

config = context.config  # alembic.ini 설정 객체 획득

# 로깅 설정 파일이 존재하면 이를 적용
if config.config_file_name is not None:
    fileConfig(config.config_file_name)  # alembic.ini의 로깅 설정 반영

# 자동 마이그레이션 시 비교 기준이 되는 메타데이터 지정
target_metadata = Base.metadata  # 프로젝트의 전체 메타데이터(테이블 정의들)


def _normalize_url_for_psycopg2(raw_url: str) -> str:
    """psycopg2용으로 DB URL을 정규화한다."""
    if not raw_url:
        return raw_url  # URL이 비어 있으면 그대로 반환

    # 1) 드라이버 스킴 보정: postgresql:// → postgresql+psycopg2://
    #    (기본 스킴이면 psycopg2 드라이버를 명시적으로 강제)
    if raw_url.startswith("postgresql://"):  # 기본 스킴이면
        raw_url = raw_url.replace(
            "postgresql://", "postgresql+psycopg2://", 1
        )  # psycopg2 스킴으로 치환

    # 2) psycopg3 전용 옵션 제거: statement_cache_size 등
    parts = urlsplit(raw_url)  # URL을 구성 요소로 분해
    query_dict = dict(parse_qsl(parts.query))  # 쿼리스트링을 dict로 변환
    query_dict.pop("statement_cache_size", None)  # psycopg3 전용 옵션 제거
    # 필요 시 추가 제거 가능:
    # for k in ("prepared_statement_cache_size",):
    #     query_dict.pop(k, None)

    new_query = urlencode(query_dict)  # dict를 다시 쿼리 문자열로 변환
    # 정규화된 URL을 재조립하여 반환
    return urlunsplit(
        (parts.scheme, parts.netloc, parts.path, new_query, parts.fragment)
    )


def run_migrations_offline() -> None:
    """오프라인 모드로 마이그레이션을 실행 (SQL 출력만 생성)."""
    url = os.getenv("DATABASE_URL")  # 환경변수에서 DB URL 읽기
    url = _normalize_url_for_psycopg2(url)  # psycopg2 호환 형태로 정규화
    context.configure(
        url=url,  # 오프라인 모드는 URL만 필요
        target_metadata=target_metadata,  # 메타데이터 제공(autogenerate 등)
        literal_binds=True,  # SQL에 값 리터럴 바인딩
        dialect_opts={"paramstyle": "named"},  # 파라미터 스타일 설정
    )
    with context.begin_transaction():  # 트랜잭션 시작
        context.run_migrations()  # 마이그레이션 실행 (SQL 생성)


def run_migrations_online() -> None:
    """온라인 모드로 마이그레이션을 실행 (실제 DB에 적용)."""
    config_section = config.get_section(
        config.config_ini_section, {}
    )  # alembic.ini의 설정 섹션 로드
    url = os.getenv("DATABASE_URL")  # 환경변수에서 DB URL 읽기
    url = _normalize_url_for_psycopg2(url)  # psycopg2 호환 형태로 정규화
    config_section["sqlalchemy.url"] = url  # Alembic이 사용할 최종 URL 주입

    # ✦ 주의: psycopg2에서는 statement_cache_size 같은 옵션을 connect_args로 절대 넣지 말 것
    connectable = engine_from_config(
        config_section,  # 엔진 설정(여기 포함된 sqlalchemy.url 사용)
        prefix="sqlalchemy.",  # 'sqlalchemy.' 접두사 옵션만 인식
        poolclass=pool.NullPool,  # 간단히 NullPool 사용(필요 시 변경 가능)
        # connect_args={}                      # psycopg2에서 불필요/호환성 문제 옵션 금지
    )

    with connectable.connect() as connection:  # DB 연결 컨텍스트
        context.configure(
            connection=connection,  # 연결 객체 주입
            target_metadata=target_metadata,  # 메타데이터 제공
        )
        with context.begin_transaction():  # 트랜잭션 시작
            context.run_migrations()  # 실제 마이그레이션 적용


# 실행 모드에 따라 분기
if context.is_offline_mode():  # 오프라인(파일 출력) 모드면
    run_migrations_offline()  # 오프라인 실행
else:  # 온라인(DB 적용) 모드면
    run_migrations_online()  # 온라인 실행
