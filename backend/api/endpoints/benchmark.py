from fastapi import APIRouter, HTTPException
from backend.evaluation.evaluator import BenchmarkEvaluator

router = APIRouter()
evaluator = BenchmarkEvaluator()

@router.get("/run")
def run_benchmark(max_questions: int = 100):
    try:
        results = evaluator.run_evaluation(max_questions=max_questions)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
