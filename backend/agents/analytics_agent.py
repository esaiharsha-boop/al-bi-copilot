import pandas as pd
from typing import Dict, Any
from backend.analytics.trend import TrendAnalyzer
from backend.analytics.ab_testing import ABTestAnalyzer
from backend.analytics.anomaly import AnomalyDetector

class StatisticalAnalyticsAgent:
    def __init__(self):
        self.agent_name = "Statistical Analytics Agent"

    def process(self, sql_output: Dict[str, Any], question: str) -> Dict[str, Any]:
        """
        Automatically determines and executes appropriate statistical analysis on query results.
        """
        df: pd.DataFrame = sql_output["dataframe"]
        q_lower = question.lower()
        
        results = {
            "agent": self.agent_name,
            "statistical_method": "Descriptive Profiling",
            "trend": None,
            "ab_test": None,
            "anomaly": None
        }

        if df.empty:
            return results

        # 1. Check for A/B segment comparison (e.g. India vs US)
        cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        num_cols = df.select_dtypes(include=['number']).columns.tolist()

        if ("compare" in q_lower or "vs" in q_lower or "india" in q_lower) and cat_cols and num_cols:
            ab_res = ABTestAnalyzer.compare_groups(df, group_col=cat_cols[0], metric_col=num_cols[0])
            results["ab_test"] = ab_res
            results["statistical_method"] = "Welch's Two-Sample t-Test & 95% Confidence Interval"

        # 2. Trend Analysis for time-series data
        if any(c for c in df.columns if 'month' in c.lower() or 'date' in c.lower() or 'time' in c.lower()):
            trend_res = TrendAnalyzer.analyze_trend(df)
            results["trend"] = trend_res
            if results["statistical_method"] == "Descriptive Profiling":
                results["statistical_method"] = "Linear Regression Slope & Relative Growth Rate"

        # 3. Anomaly Detection
        if num_cols:
            anomaly_res = AnomalyDetector.detect_anomalies(df)
            results["anomaly"] = anomaly_res

        return results
