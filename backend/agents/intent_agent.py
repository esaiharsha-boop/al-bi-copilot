from typing import Dict, Any, Optional
from backend.semantic_layer.engine import SemanticEngine

class BusinessIntentAgent:
    def __init__(self):
        self.agent_name = "Business Intent Agent"

    def process(self, question: str, previous_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Parses natural language question, maps business terms to metric catalog, and extracts conversational filters.
        """
        semantic_info = SemanticEngine.build_semantic_query(question, previous_context=previous_context)
        
        return {
            "agent": self.agent_name,
            "raw_question": question,
            "metric_name": semantic_info["metric_name"],
            "display_name": semantic_info["display_name"],
            "applied_filters": semantic_info["applied_filters"],
            "source_tables": semantic_info["source_tables"],
            "generated_sql_template": semantic_info["generated_sql"]
        }
