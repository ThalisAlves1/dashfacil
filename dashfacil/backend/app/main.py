from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.upload import router as upload_router
from app.routes.dashboard import router as dashboard_router
from app.routes.saved_dashboards import router as saved_dashboards_router

app = FastAPI(
    title="DashFácil API",
    description="API para análise automática de planilhas e geração de dashboards.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(saved_dashboards_router, prefix="/api")


@app.get("/")
def home():
    return {
        "message": "DashFácil API funcionando",
        "status": "online"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }