from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Mini VCS API", description="REST wrapper around Python Mini VCS core logic")

# Handle CORS for React Frontend later
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from api.routes import repo, commit, tree, debug
from fastapi import APIRouter
import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

api_router = APIRouter(prefix="/api")
api_router.include_router(repo.router)
api_router.include_router(commit.router)
api_router.include_router(tree.router)
api_router.include_router(debug.router)

app.include_router(api_router)

static_dir = os.path.join(os.path.dirname(__file__), 'static')

@app.get("/")
def read_root():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Mini VCS API is running. UI not built."}

if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
