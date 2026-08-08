import pandas as pd
import numpy as np
import json
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any

class AutomatedChartBuilder:
    @staticmethod
    def select_and_build_chart(df: pd.DataFrame, metric_name: str = "Metric") -> Dict[str, Any]:
        """
        Automatically inspects dataset structure and statistical intent to construct optimal Plotly charts.
        Returns: Plotly JSON spec & chart configuration.
        """
        cols = list(df.columns)
        if len(cols) == 0:
            return {"chart_type": "none", "plotly_spec": {}}

        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

        chart_type = "bar"
        fig = None

        # 1. Time Series Line Chart (if time/month column present)
        time_cols = [c for c in cols if 'month' in c.lower() or 'date' in c.lower() or 'time' in c.lower() or 'period' in c.lower()]
        if time_cols and num_cols:
            chart_type = "line"
            t_col = time_cols[0]
            val_col = num_cols[0]
            
            if cat_cols and len(cat_cols) > 0 and cat_cols[0] != t_col:
                fig = px.line(df, x=t_col, y=val_col, color=cat_cols[0], markers=True, title=f"{metric_name.title()} Trend over Time")
            else:
                fig = px.line(df, x=t_col, y=val_col, markers=True, title=f"{metric_name.title()} Trend over Time")
                
        # 2. Funnel / Conversion Chart
        elif "funnel" in metric_name.lower() or "conversion" in metric_name.lower():
            chart_type = "funnel"
            val_col = num_cols[0] if num_cols else cols[1]
            cat_col = cat_cols[0] if cat_cols else cols[0]
            fig = px.funnel(df, x=val_col, y=cat_col, title=f"{metric_name.title()} Funnel Analysis")

        # 3. Categorical Comparison Bar Chart
        elif cat_cols and num_cols:
            chart_type = "bar"
            cat_col = cat_cols[0]
            val_col = num_cols[0]
            fig = px.bar(df, x=cat_col, y=val_col, color=cat_col, title=f"{metric_name.title()} Comparison by {cat_col.title()}")

        # 4. Scatter Plot (if 2+ numerical columns)
        elif len(num_cols) >= 2:
            chart_type = "scatter"
            fig = px.scatter(df, x=num_cols[0], y=num_cols[1], trendline="ols", title=f"Correlation: {num_cols[0]} vs {num_cols[1]}")

        # 5. Histogram (single numerical column)
        elif len(num_cols) == 1:
            chart_type = "histogram"
            fig = px.histogram(df, x=num_cols[0], title=f"Distribution of {num_cols[0]}")

        else:
            chart_type = "bar"
            fig = px.bar(df, x=cols[0], y=cols[1] if len(cols) > 1 else cols[0], title=f"{metric_name.title()} Analysis")

        # Apply dark theme glassmorphic styling to Plotly figure
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(15, 23, 42, 0.8)",
            plot_bgcolor="rgba(15, 23, 42, 0.4)",
            font=dict(family="Outfit, sans-serif", color="#f8fafc"),
            margin=dict(l=40, r=40, t=50, b=40)
        )

        plotly_spec = json.loads(fig.to_json())
        return {
            "chart_type": chart_type,
            "title": fig.layout.title.text if fig.layout.title else "BI Analysis",
            "plotly_spec": plotly_spec
        }
