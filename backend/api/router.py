from fastapi import APIRouter
from backend.api.endpoints import query, metrics, benchmark, observability

api_router = APIRouter()

api_router.include_router(query.router, prefix="/copilot", tags=["Natural Language Copilot"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["Semantic Layer Metric Catalog"])
api_router.include_router(benchmark.router, prefix="/benchmark", tags=["100-Question Evaluation Benchmark"])
api_router.include_router(observability.router, prefix="/observability", tags=["Audit & Telemetry Logs"])
