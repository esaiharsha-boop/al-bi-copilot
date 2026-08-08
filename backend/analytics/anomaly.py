import numpy as np
import pandas as pd
from typing import Dict, Any, List

class AnomalyDetector:
    @staticmethod
    def detect_anomalies(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Identifies statistical anomalies using Z-score thresholding (|Z| > 2.0).
        """
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if not num_cols:
            return {"anomalies_detected": 0, "anomalies": []}

        metric_col = num_cols[0]
        series = df[metric_col].dropna()
        
        if len(series) < 3:
            return {"anomalies_detected": 0, "anomalies": []}

        mean = np.mean(series)
        std = np.std(series) + 1e-5
        
        z_scores = (series - mean) / std
        anomalous_indices = series[np.abs(z_scores) > 2.0].index.tolist()
        
        anomalies_list = []
        for idx in anomalous_indices:
            row_dict = df.loc[idx].to_dict()
            z_val = float(round(z_scores.loc[idx], 2))
            anomalies_list.append({
                "index": int(idx),
                "metric_value": float(round(series.loc[idx], 2)),
                "z_score": z_val,
                "row_details": row_dict
            })

        return {
            "metric_column": metric_col,
            "mean": round(float(mean), 2),
            "std": round(float(std), 2),
            "anomalies_count": len(anomalies_list),
            "anomalies": anomalies_list,
            "summary": f"Detected {len(anomalies_list)} statistical anomalies exceeding 2.0 standard deviations."
        }
