from fastapi import APIRouter, Depends, HTTPException
from supabase import Client
from database import get_db
from schemas import PostCreate, PostResponse, PostDetailResponse
from openai_client import refine_post

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("", response_model=PostDetailResponse, status_code=201)
def create_post(post_in: PostCreate, supabase: Client = Depends(get_db)):
    """게시글 등록 → real_post 저장 → OpenAI 교정 → fake_post 저장"""
    # 1. 사용자 원본을 real_post에 저장
    real_data = {
        "author": post_in.author,
        "title": post_in.title,
        "content": post_in.content,
    }
    real_res = supabase.table("real_post").insert(real_data).execute()
    if not real_res.data:
        raise HTTPException(status_code=500, detail="게시글 저장 실패")
    
    real = real_res.data[0]
    post_id = real["id"]

    # 2. OpenAI로 교정 후 fake_post에 저장
    try:
        refined = refine_post(real["title"], real["content"])
        fake_data = {
            "id": post_id,
            "author": real["author"],
            "title": refined["ai_title"],
            "content": refined["ai_content"],
        }
        supabase.table("fake_post").insert(fake_data).execute()
    except Exception as e:
        print(f"OpenAI Refinement failed: {e}")
        # OpenAI 실패 시 fake_post 없이 real_post만 반환
        pass

    # 상세 정보 조회를 위해 다시 조회 (fake_post 포함)
    return get_post(post_id, supabase)


@router.get("", response_model=list[PostResponse])
def get_posts(supabase: Client = Depends(get_db)):
    """게시글 목록 조회 (최신순, fake_post 포함)"""
    res = (
        supabase.table("real_post")
        .select("*, fake_post(*)")
        .order("created_at", desc=True)
        .execute()
    )
    return res.data


@router.get("/{post_id}", response_model=PostDetailResponse)
def get_post(post_id: int, supabase: Client = Depends(get_db)):
    """게시글 상세 조회 (fake_post + 댓글 포함)"""
    res = (
        supabase.table("real_post")
        .select("*, fake_post(*), real_comment(*, fake_comment(*))")
        .eq("id", post_id)
        .single()
        .execute()
    )
    
    if not res.data:
        raise HTTPException(status_code=404, detail="게시글을 찾을 수 없습니다.")
    
    # Supabase 조인 시 'real_comment'로 들어오므로 'comments'로 별칭 처리 (schemas 호환용)
    post = res.data
    post["comments"] = post.pop("real_comment", [])
    
    return post
