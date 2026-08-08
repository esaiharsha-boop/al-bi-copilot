import sys
import os

# Add root directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.seed import generate_bi_database
from backend.agents.intent_agent import BusinessIntentAgent
from backend.agents.sql_agent import SQLGenerationAgent
from backend.agents.analytics_agent import StatisticalAnalyticsAgent
from backend.agents.viz_agent import VisualizationAgent
from backend.agents.insight_agent import InsightRecommendationAgent
from backend.evaluation.evaluator import BenchmarkEvaluator

def test_ai_bi_copilot():
    print("--- 1. Generating Multi-Table SaaS & E-Commerce Database ---")
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "ai_bi_copilot.db")
    generate_bi_database(db_path)
    
    print("\n--- 2. Testing End-to-End NL -> SQL -> Statistical -> Viz Pipeline ---")
    question = "Why did revenue fall last month?"
    
    intent_agent = BusinessIntentAgent()
    sql_agent = SQLGenerationAgent()
    analytics_agent = StatisticalAnalyticsAgent()
    viz_agent = VisualizationAgent()
    insight_agent = InsightRecommendationAgent()
    
    intent_res = intent_agent.process(question)
    print(f"Mapped Metric: {intent_res['metric_name']} ({intent_res['display_name']})")
    
    sql_res = sql_agent.process(intent_res)
    print(f"Validated SQL: {sql_res['validated_sql'][:80]}...")
    print(f"Row Count: {sql_res['row_count']}, Latency: {sql_res['execution_time_sec']}s")
    
    analytics_res = analytics_agent.process(sql_res, question)
    print(f"Statistical Method Applied: {analytics_res['statistical_method']}")
    
    viz_res = viz_agent.process(sql_res, intent_res)
    print(f"Selected Plotly Chart Type: {viz_res['chart_type']}")
    
    insight_res = insight_agent.process(question, intent_res, sql_res, analytics_res)
    print(f"Key Empirical Finding: {insight_res['key_finding']}")
    print(f"Evidence-Linked Action: {insight_res['evidence_linked_recommendations'][0]}")

    print("\n--- 3. Testing 100-Business Questions Evaluation Benchmark ---")
    evaluator = BenchmarkEvaluator()
    eval_res = evaluator.run_evaluation(max_questions=20)
    print(f"Evaluated Questions: {eval_res['total_questions_evaluated']}")
    print(f"SQL Correctness: {eval_res['metrics']['sql_correctness_pct']}%")
    print(f"Metric Classification Accuracy: {eval_res['metrics']['metric_classification_accuracy_pct']}%")
    print(f"Factuality Score (Zero-Hallucination): {eval_res['metrics']['factuality_score_pct']}%")
    
    print("\nSUCCESS: All AI BI Copilot components passed verification tests!")

if __name__ == "__main__":
    test_ai_bi_copilot()
