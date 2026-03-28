import os
from dotenv import load_dotenv, find_dotenv
from supabase import create_client, Client

# 로컬 개발 시 .env 자동 로드 (docker-compose에서도 주입됨)
load_dotenv(find_dotenv(usecwd=True))

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL 또는 SUPABASE_KEY 환경변수가 설정되지 않았습니다.")

# Supabase 클라이언트 초기화
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def get_db():
    """Supabase 클라이언트를 반환합니다. (기존 SQLAlchemy 패턴 호환용)"""
    return supabase
