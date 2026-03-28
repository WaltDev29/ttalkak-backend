from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


# ── FakeComment (LLM 생성 학술 비평) ────────────────────────
class FakeCommentResponse(BaseModel):
    id: int
    author: Optional[str] = None
    content: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ── RealComment (사용자 원본 댓글) ──────────────────────────
class CommentCreate(BaseModel):
    author: Optional[str] = None
    content: str


class CommentResponse(BaseModel):
    id: int
    post_id: Optional[int] = None
    author: Optional[str] = None
    content: Optional[str] = None
    likes: int = 0
    dislikes: int = 0
    created_at: datetime
    fake_comment: Optional[FakeCommentResponse] = None

    model_config = {"from_attributes": True}


# ── FakePost (LLM 생성 논문) ──────────────────────────────────
class FakePostResponse(BaseModel):
    id: int
    author: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ── RealPost (사용자 원본 게시글) ───────────────────────────────
class PostCreate(BaseModel):
    author: Optional[str] = None
    title: str
    content: str


class PostResponse(BaseModel):
    id: int
    author: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    created_at: datetime
    fake_post: Optional[FakePostResponse] = None

    model_config = {"from_attributes": True}


class PostDetailResponse(PostResponse):
    comments: List[CommentResponse] = []
