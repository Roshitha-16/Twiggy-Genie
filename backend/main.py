
from contextlib import asynccontextmanager
from fastapi import FastAPI

from backend.dataset import get_dataset_summary
from backend.database import Base, engine
from backend import models

from backend.users import router as users_router
from backend.commerce import router as commerce_router
from backend.cart import router as cart_router
from backend.orders import router as orders_router
from backend.chat import router as chat_router
from backend.mcp_server import mcp

Base.metadata.create_all(bind=engine)

mcp_app = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    stateless_http=True,
    json_response=True
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp_app.router.lifespan_context(mcp_app):
        print("Twiggy Genie MCP server started")
        yield


app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering assistant using MCP",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(users_router)
app.include_router(commerce_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Twiggy Genie Backend"
    }


@app.get("/api/dataset")
def dataset_summary():
    return get_dataset_summary()


app.mount("/", mcp_app)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://twiggy-genie-frontend-nlih.onrender.com"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)