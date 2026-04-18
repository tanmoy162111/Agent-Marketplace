from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import auth
from .routers import agents
from .routers import tasks
from .routers import installations
from .routers import admin
from .routers import analytics
from .routers.reviews import router as reviews_router

app = FastAPI(title="AgentMarket API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(agents.router, prefix="/agents", tags=["agents"])
app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
app.include_router(installations.router, prefix="/installations", tags=["installations"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
app.include_router(reviews_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
