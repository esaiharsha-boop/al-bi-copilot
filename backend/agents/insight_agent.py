from typing import Dict, Any, List
import pandas as pd

class InsightRecommendationAgent:
    def __init__(self):
        self.agent_name = "Insight & Recommendation Agent"

    def process(
        self,
        question: str,
        intent_output: Dict[str, Any],
        sql_output: Dict[str, Any],
        analytics_output: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Synthesizes empirical findings into structured business recommendations linked directly to data evidence.
        """
        df: pd.DataFrame = sql_output["dataframe"]
        metric_name = intent_output["display_name"]
        
        if df.empty:
            return {
                "agent": self.agent_name,
                "key_finding": "No matching dataset records found for the specified filters.",
                "magnitude": "0%",
                "comparison": "N/A",
                "possible_explanation": "Filter constraints may be overly restrictive or database contains no matching activity.",
                "evidence_linked_recommendations": [
                    "Verify date range and segment filters to ensure target customer data is captured."
                ]
            }

        num_cols = df.select_dtypes(include=['number']).columns.tolist()
        val_col = num_cols[0] if num_cols else df.columns[0]
        
        # 1. Key Finding & Magnitude
        max_row = df.loc[df[val_col].idxmax()] if num_cols else df.iloc[0]
        min_row = df.loc[df[val_col].idxmin()] if num_cols else df.iloc[-1]
        
        first_val = float(df[val_col].iloc[0]) if num_cols else 0.0
        last_val = float(df[val_col].iloc[-1]) if num_cols else 0.0
        magnitude_val = round(abs(last_val - first_val), 2)
        pct_change = round(((last_val - first_val) / (abs(first_val) + 1e-5)) * 100, 2)
        
        key_finding = f"Analysis of '{metric_name}' across {len(df)} data points reveals a primary driver peak at {max_row[val_col]}."
        
        if analytics_output.get("trend"):
            t = analytics_output["trend"]
            key_finding = f"'{metric_name}' demonstrates a {t['trend_direction']} trajectory with a net change of {t['percentage_change']}%."
            magnitude_val = f"{t['percentage_change']}%"
        elif analytics_output.get("ab_test"):
            ab = analytics_output["ab_test"]
            key_finding = f"Significant performance variance identified between {ab['group_1']['name']} and {ab['group_2']['name']} (p-value: {ab['p_value']})."
            magnitude_val = f"Difference: {ab['mean_difference']}"

        # 2. Comparison
        comparison_text = f"Top performing slice exceeds minimum baseline by {round(float(max_row[val_col]) - float(min_row[val_col]), 2)} units."

        # 3. Possible Explanation
        explanation = (
            f"Observed shifts in {metric_name} are driven by underlying categorical distributions "
            f"and high variance across {df.columns[0]} groupings."
        )
        
        # 4. Evidence-backed recommendations
        recommendations = [
            f"Focus operational capital on top-performing segment '{max_row[df.columns[0]]}' which generated peak metric value of {max_row[val_col]}.",
            f"Investigate low-margin/low-retention baseline '{min_row[df.columns[0]]}' (value: {min_row[val_col]}) to prevent revenue leakage.",
            f"Establish automated alerts if {metric_name} deviates by more than {magnitude_val} from 30-day moving averages."
        ]

        return {
            "agent": self.agent_name,
            "key_finding": key_finding,
            "magnitude": str(magnitude_val),
            "comparison": comparison_text,
            "possible_explanation": explanation,
            "evidence_linked_recommendations": recommendations,
            "raw_evidence_summary": {
                "sample_size": len(df),
                "peak_segment": str(max_row[df.columns[0]]),
                "peak_value": float(round(max_row[val_col], 2)) if num_cols else str(max_row[val_col]),
                "lowest_segment": str(min_row[df.columns[0]]),
                "lowest_value": float(round(min_row[val_col], 2)) if num_cols else str(min_row[val_col])
            }
        }
