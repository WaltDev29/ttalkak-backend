from fastapi import APIRouter, Depends, HTTPException
from supabase import Client
from database import get_db
from schemas import CommentCreate, CommentResponse
from openai_client import refine_comment

router = APIRouter(prefix="/posts", tags=["comments"])


@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=201)
def create_comment(post_id: int, comment_in: CommentCreate, supabase: Client = Depends(get_db)):
    """댓글 등록 → real_comment 저장 → OpenAI 학술 비평 변환 → fake_comment 저장"""
    # 1. 게시글 존재 확인
    post_res = supabase.table("real_post").select("id").eq("id", post_id).single().execute()
    if not post_res.data:
        raise HTTPException(status_code=404, detail="게시글을 찾을 수 없습니다.")

    # 2. 사용자 원본 댓글 저장
    real_data = {
        "post_id": post_id,
        "author": comment_in.author,
        "content": comment_in.content
    }
    real_res = supabase.table("real_comment").insert(real_data).execute()
    if not real_res.data:
        raise HTTPException(status_code=500, detail="댓글 저장 실패")
    
    real = real_res.data[0]
    comment_id = real["id"]

    # 3. OpenAI를 통한 학술적 심사평 변환 및 저장
    try:
        refined = refine_comment(real["content"])
        fake_data = {
            "id": comment_id,
            "author": "학계 심사 위원",
            "content": refined["ai_content"]
        }
        supabase.table("fake_comment").insert(fake_data).execute()
    except Exception as e:
        print(f"Comment refinement failed: {e}")
        # OpenAI 실패 시 fake_comment 없이 real_comment만 반환
        pass

    # 최종 조회 (fake_comment 포함)
    return get_comment(comment_id, supabase)


@router.get("/{post_id}/comments", response_model=list[CommentResponse])
def list_comments(post_id: int, supabase: Client = Depends(get_db)):
    """특정 게시글의 댓글 목록 조회 (real_comment + fake_comment 포함)"""
    res = (
        supabase.table("real_comment")
        .select("*, fake_comment(*)")
        .eq("post_id", post_id)
        .order("created_at", desc=False)
        .execute()
    )
    return res.data


def get_comment(comment_id: int, supabase: Client):
    """단일 댓글 조회용 헬퍼 함수"""
    res = supabase.table("real_comment").select("*, fake_comment(*)").eq("id", comment_id).single().execute()
    return res.data
