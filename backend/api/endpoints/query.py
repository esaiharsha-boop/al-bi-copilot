from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from backend.agents.intent_agent import BusinessIntentAgent
from backend.agents.sql_agent import SQLGenerationAgent
from backend.agents.analytics_agent import StatisticalAnalyticsAgent
from backend.agents.viz_agent import VisualizationAgent
from backend.agents.insight_agent import InsightRecommendationAgent
from backend.observability.logger import obs_logger

router = APIRouter()

class CopilotQueryRequest(BaseModel):
    question: str
    session_id: Optional[str] = "default_session"
    previous_context: Optional[Dict[str, Any]] = None

intent_agent = BusinessIntentAgent()
sql_agent = SQLGenerationAgent()
analytics_agent = StatisticalAnalyticsAgent()
viz_agent = VisualizationAgent()
insight_agent = InsightRecommendationAgent()

# Store session contexts
session_contexts: Dict[str, Dict[str, Any]] = {}

@router.post("/ask")
def process_natural_language_query(req: CopilotQueryRequest):
    try:
        session_ctx = session_contexts.get(req.session_id, {})
        if req.previous_context:
            session_ctx.update(req.previous_context)
            
        # 1. Natural Language Intent & Metric Mapping
        intent_res = intent_agent.process(req.question, previous_context=session_ctx)
        
        # 2. SQL Safety Validation & Execution
        sql_res = sql_agent.process(intent_res)
        
        # 3. Automated Statistical Reasoning
        analytics_res = analytics_agent.process(sql_res, req.question)
        
        # 4. Visualization Selection
        viz_res = viz_agent.process(sql_res, intent_res)
        
        # 5. Evidence-Backed Recommendation Engine
        insight_res = insight_agent.process(req.question, intent_res, sql_res, analytics_res)

        # Update Session Context for conversational multi-turn followups
        session_contexts[req.session_id] = {
            "previous_metric": intent_res["metric_name"],
            "previous_filters": intent_res["applied_filters"],
            "previous_sql": sql_res["validated_sql"]
        }

        # Format dataframe preview for table view
        df_records = sql_res["dataframe"].head(100).to_dict(orient="records") if not sql_res["dataframe"].empty else []

        # 6. Observability Audit Logging
        obs_logger.log_query_execution(
            user_question=req.question,
            generated_sql=sql_res["validated_sql"],
            execution_time_sec=sql_res["execution_time_sec"],
            row_count=sql_res["row_count"],
            statistical_method=analytics_res["statistical_method"],
            chart_type=viz_res["chart_type"],
            final_answer_summary=insight_res["key_finding"]
        )

        return {
            "question": req.question,
            "session_id": req.session_id,
            "intent": {
                "metric_name": intent_res["metric_name"],
                "display_name": intent_res["display_name"],
                "applied_filters": intent_res["applied_filters"]
            },
            "transparency": {
                "generated_sql": sql_res["validated_sql"],
                "execution_time_sec": sql_res["execution_time_sec"],
                "row_count": sql_res["row_count"],
                "source_tables": sql_res["source_tables"],
                "statistical_method": analytics_res["statistical_method"],
                "warnings": sql_res["warnings"]
            },
            "statistical_analysis": analytics_res,
            "visualization": viz_res,
            "insights": insight_res,
            "table_data": {
                "columns": list(sql_res["dataframe"].columns) if not sql_res["dataframe"].empty else [],
                "rows": df_records
            }
        }
    except Exception as e:
        obs_logger.log_query_execution(
            user_question=req.question,
            generated_sql="",
            execution_time_sec=0.0,
            row_count=0,
            statistical_method="Error",
            chart_type="none",
            final_answer_summary="Execution failed",
            errors=[str(e)]
        )
        raise HTTPException(status_code=400, detail=str(e))
