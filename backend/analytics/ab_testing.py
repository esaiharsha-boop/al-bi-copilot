import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Any

class ABTestAnalyzer:
    @staticmethod
    def compare_groups(df: pd.DataFrame, group_col: str, metric_col: str) -> Dict[str, Any]:
        """
        Runs Welch's two-sample t-test and computes 95% confidence intervals between two segments.
        """
        groups = df[group_col].dropna().unique()
        if len(groups) < 2:
            return {"statistically_significant": False, "summary": "Less than 2 unique groups found for comparison."}

        g1_name, g2_name = str(groups[0]), str(groups[1])
        g1_vals = df[df[group_col] == groups[0]][metric_col].dropna().values
        g2_vals = df[df[group_col] == groups[1]][metric_col].dropna().values

        if len(g1_vals) < 3 or len(g2_vals) < 3:
            return {"statistically_significant": False, "summary": "Sample sizes too small for reliable t-test."}

        mean1, std1 = np.mean(g1_vals), np.std(g1_vals, ddof=1)
        mean2, std2 = np.mean(g2_vals), np.std(g2_vals, ddof=1)

        # Welch's t-test (unequal variance)
        t_stat, p_val = stats.ttest_ind(g1_vals, g2_vals, equal_var=False)

        # 95% Confidence Interval for mean difference
        diff = mean1 - mean2
        se_diff = np.sqrt((std1**2 / len(g1_vals)) + (std2**2 / len(g2_vals)))
        ci_lower = round(diff - 1.96 * se_diff, 2)
        ci_upper = round(diff + 1.96 * se_diff, 2)

        is_sig = bool(p_val < 0.05)

        return {
            "group_1": {"name": g1_name, "mean": round(float(mean1), 2), "sample_size": len(g1_vals)},
            "group_2": {"name": g2_name, "mean": round(float(mean2), 2), "sample_size": len(g2_vals)},
            "mean_difference": round(float(diff), 2),
            "confidence_interval_95": [ci_lower, ci_upper],
            "p_value": round(float(p_val), 4),
            "statistically_significant": is_sig,
            "summary": (
                f"Comparison between '{g1_name}' (mean: {round(mean1,2)}) and '{g2_name}' (mean: {round(mean2,2)}) "
                f"yielded a p-value of {round(p_val,4)} ({'Statistically Significant' if is_sig else 'Not Statistically Significant'})."
            )
        }
