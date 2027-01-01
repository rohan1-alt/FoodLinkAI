from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import donations
from contextlib import asynccontextmanager
from app.routers import donations, auth, ai


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables automatically on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="FoodLink AI",
    description="Real-time AI-powered food rescue platform",
    version="1.0.0",
    lifespan=lifespan,
)

# ---------------------------------
# CORS CONFIGURATION (Phase 4)
# ---------------------------------
# NOTE: allow_origins=["*"] is NOT allowed together with
# allow_credentials=True per the CORS spec — browsers will block it.
# So we list actual allowed origins explicitly instead.
ALLOWED_ORIGINS = [
    "https://food-link-ai-ten.vercel.app",
    "https://food-link-ai-git-main-ro-ro5.vercel.app",
    "https://food-link-pa71ygc8r-ro-ro5.vercel.app",
    "http://localhost:5173", "http://127.0.0.1:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register your endpoints
app.include_router(donations.router)
app.include_router(auth.router)
app.include_router(ai.router)


@app.get("/health")
async def root():
    return {"message": "FoodLink AI Backend is operational with CORS enabled!"}

from app.routers import basket
app.include_router(basket.router)

# The optional bundled SPA is served from the same origin as the API.
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
dist = Path(__file__).resolve().parents[1]/'frontend/dist'
if (dist/'index.html').is_file():
    app.mount('/assets',StaticFiles(directory=dist/'assets'),name='assets')

    @app.get('/favicon.svg', include_in_schema=False)
    def favicon():
        return FileResponse(dist/'favicon.svg')

    @app.get('/', include_in_schema=False)
    @app.get('/login', include_in_schema=False)
    @app.get('/register', include_in_schema=False)
    @app.get('/impact', include_in_schema=False)
    @app.get('/dashboard/{role}', include_in_schema=False)
    def spa():
        return FileResponse(dist/'index.html')
