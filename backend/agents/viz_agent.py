from typing import Dict, Any
import pandas as pd
from backend.visualization.chart_builder import AutomatedChartBuilder

class VisualizationAgent:
    def __init__(self):
        self.agent_name = "Visualization Agent"

    def process(self, sql_output: Dict[str, Any], intent_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Selects optimal visualization type (Line, Bar, Scatter, Funnel, Histogram) and builds Plotly spec.
        """
        df: pd.DataFrame = sql_output["dataframe"]
        metric_name = intent_output["display_name"]

        if df.empty:
            return {"agent": self.agent_name, "chart_type": "none", "plotly_spec": {}}

        chart_info = AutomatedChartBuilder.select_and_build_chart(df, metric_name=metric_name)
        return {
            "agent": self.agent_name,
            "chart_type": chart_info["chart_type"],
            "title": chart_info["title"],
            "plotly_spec": chart_info["plotly_spec"]
        }
