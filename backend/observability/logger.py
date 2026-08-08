import json
import time
import os
from typing import Dict, Any, List

class ObservabilityLogger:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.log_dir = os.path.join(base_dir, "logs")
        os.makedirs(self.log_dir, exist_ok=True)
        self.log_file = os.path.join(self.log_dir, "audit_telemetry.jsonl")

    def log_query_execution(
        self,
        user_question: str,
        generated_sql: str,
        execution_time_sec: float,
        row_count: int,
        statistical_method: str,
        chart_type: str,
        final_answer_summary: str,
        errors: List[str] = None
    ) -> Dict[str, Any]:
        """
        Logs complete query execution lifecycle for observability and security auditing.
        """
        record = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "user_question": user_question,
            "generated_sql": generated_sql,
            "execution_time_sec": execution_time_sec,
            "row_count": row_count,
            "statistical_method": statistical_method,
            "chart_type": chart_type,
            "final_answer_summary": final_answer_summary,
            "errors": errors or [],
            "status": "ERROR" if errors else "SUCCESS"
        }

        try:
            with open(self.log_file, "a") as f:
                f.write(json.dumps(record) + "\n")
        except Exception as e:
            print(f"Observability logging error: {str(e)}")

        return record

obs_logger = ObservabilityLogger()
