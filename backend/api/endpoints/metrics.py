from fastapi import APIRouter
from backend.semantic_layer.metrics import SEMANTIC_METRICS

router = APIRouter()

@router.get("/catalog")
def get_semantic_metrics_catalog():
    return {
        "metrics": [
            {
                "name": m.name,
                "display_name": m.display_name,
                "description": m.description,
                "aliases": m.aliases,
                "source_tables": m.source_tables,
                "default_aggregation": m.default_aggregation
            }
            for m in SEMANTIC_METRICS.values()
        ]
    }
