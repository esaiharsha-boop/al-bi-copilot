import numpy as np
import pandas as pd
from typing import Dict, Any

class TrendAnalyzer:
    @staticmethod
    def analyze_trend(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculates metric trends, growth rates, percentage changes, and direction.
        """
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if not num_cols:
            return {"trend_direction": "stable", "summary": "No numerical metric column present for trend analysis."}
            
        metric_col = num_cols[0]
        series = df[metric_col].dropna().values
        
        if len(series) < 2:
            return {"trend_direction": "stable", "summary": "Insufficient data points for trend computation."}

        first_val = float(series[0])
        last_val = float(series[-1])
        pct_change = float(round(((last_val - first_val) / (abs(first_val) + 1e-5)) * 100, 2))
        
        # Calculate linear slope
        x = np.arange(len(series))
        slope, _ = np.polyfit(x, series, 1)
        
        if pct_change < -5.0 or slope < -0.1:
            direction = "declining"
        elif pct_change > 5.0 or slope > 0.1:
            direction = "growing"
        else:
            direction = "stable"

        return {
            "metric_column": metric_col,
            "first_value": round(first_val, 2),
            "last_value": round(last_val, 2),
            "percentage_change": pct_change,
            "slope": round(float(slope), 4),
            "trend_direction": direction,
            "summary": f"Metric '{metric_col}' exhibits a {direction} trend with a net change of {pct_change}% (slope: {round(float(slope), 2)})."
        }
