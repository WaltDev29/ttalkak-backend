from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import posts, comments

app = FastAPI(title="Community API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(posts.router)
app.include_router(comments.router)


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Community API is running"}