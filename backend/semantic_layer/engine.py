import re
from typing import Dict, Any, List, Optional
from backend.semantic_layer.metrics import SEMANTIC_METRICS, MetricDefinition

class SemanticEngine:
    @staticmethod
    def identify_metric(question: str) -> MetricDefinition:
        q_lower = question.lower()
        
        # Priority keyword search
        for metric_key, metric_def in SEMANTIC_METRICS.items():
            for alias in metric_def.aliases:
                if alias in q_lower:
                    return metric_def
                    
        # Fallback default
        return SEMANTIC_METRICS["revenue"]

    @staticmethod
    def extract_filters(question: str) -> Dict[str, str]:
        filters = {}
        q_lower = question.lower()
        
        # Country filters
        if "india" in q_lower and "us" in q_lower:
            filters["country_in"] = "('India', 'US')"
        elif "india" in q_lower:
            filters["country"] = "'India'"
        elif "us" in q_lower or "united states" in q_lower:
            filters["country"] = "'US'"
        elif "uk" in q_lower:
            filters["country"] = "'UK'"

        # Customer segment filters
        if "enterprise" in q_lower:
            filters["segment"] = "'Enterprise'"
        elif "mid-market" in q_lower or "mid market" in q_lower:
            filters["segment"] = "'Mid-Market'"
        elif "smb" in q_lower:
            filters["segment"] = "'SMB'"

        # Status or product specific
        if "churn" in q_lower:
            filters["status"] = "'Churned'"

        return filters

    @staticmethod
    def build_semantic_query(question: str, previous_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Translates natural language questions into structured semantic SQL parameters.
        Supports multi-turn conversational context overrides.
        """
        metric_def = SemanticEngine.identify_metric(question)
        filters = SemanticEngine.extract_filters(question)
        
        # Multi-turn context handling
        if previous_context and "previous_metric" in previous_context:
            if not any(alias in question.lower() for alias in ["revenue", "margin", "churn", "retention", "ltv"]):
                # Keep previous metric if user asks follow-up like "Now only show enterprise customers"
                metric_name = previous_context["previous_metric"]
                if metric_name in SEMANTIC_METRICS:
                    metric_def = SEMANTIC_METRICS[metric_name]
            
            # Combine filters with previous context
            if "previous_filters" in previous_context:
                prev_filters = previous_context["previous_filters"]
                for k, v in prev_filters.items():
                    if k not in filters:
                        filters[k] = v

        q_lower = question.lower()
        
        # 1. "Why did revenue fall last month?" / Trend query
        if "revenue" in metric_def.name and ("fall" in q_lower or "drop" in q_lower or "last month" in q_lower or "decline" in q_lower):
            sql = """
            WITH monthly_revenue AS (
                SELECT 
                    strftime('%Y-%m', order_date) AS month,
                    SUM(total_amount) AS current_revenue,
                    LAG(SUM(total_amount), 1) OVER (ORDER BY strftime('%Y-%m', order_date)) AS previous_revenue
                FROM orders
                WHERE status = 'Completed'
                GROUP BY 1
            )
            SELECT 
                month,
                current_revenue,
                previous_revenue,
                ROUND(current_revenue - previous_revenue, 2) AS absolute_change,
                ROUND(((current_revenue - previous_revenue) / NULLIF(previous_revenue, 0)) * 100, 2) AS percentage_drop
            FROM monthly_revenue
            ORDER BY month DESC
            LIMIT 12
            """
            
        # 2. "Which customer segment is growing fastest?" / Segmentation query
        elif "fastest" in q_lower or "segment" in q_lower or "growing" in q_lower:
            sql = """
            WITH segment_growth AS (
                SELECT 
                    c.segment,
                    strftime('%Y-%m', o.order_date) AS month,
                    SUM(o.total_amount) AS monthly_revenue
                FROM orders o
                JOIN customers c ON o.customer_id = c.customer_id
                WHERE o.status = 'Completed'
                GROUP BY 1, 2
            ),
            ranked_growth AS (
                SELECT 
                    segment,
                    month,
                    monthly_revenue,
                    LAG(monthly_revenue, 1) OVER (PARTITION BY segment ORDER BY month) AS prev_month_revenue
                FROM segment_growth
            )
            SELECT 
                segment,
                SUM(monthly_revenue) AS total_revenue,
                COUNT(DISTINCT month) AS active_months,
                ROUND(AVG((monthly_revenue - prev_month_revenue) / NULLIF(prev_month_revenue, 0)) * 100, 2) AS avg_monthly_growth_rate
            FROM ranked_growth
            GROUP BY 1
            ORDER BY avg_monthly_growth_rate DESC
            """

        # 3. "Compare retention between India and the US." / Cohort Retention comparison query
        elif "retention" in metric_def.name or ("india" in q_lower and "us" in q_lower):
            sql = """
            WITH country_cohorts AS (
                SELECT 
                    c.country,
                    strftime('%Y-%m', c.created_at) AS cohort_month,
                    COUNT(DISTINCT c.customer_id) AS total_signed_up,
                    COUNT(DISTINCT o.customer_id) AS retained_active_customers
                FROM customers c
                LEFT JOIN orders o ON c.customer_id = o.customer_id
                WHERE c.country IN ('India', 'US')
                GROUP BY 1, 2
            )
            SELECT 
                country,
                cohort_month,
                total_signed_up,
                retained_active_customers,
                ROUND((retained_active_customers * 100.0 / NULLIF(total_signed_up, 0)), 2) AS retention_rate_pct
            FROM country_cohorts
            ORDER BY cohort_month ASC, country DESC
            """

        # 4. "Which products have declining margins?" / Margin analysis query
        elif "gross_margin" in metric_def.name or "margin" in q_lower:
            sql = """
            SELECT 
                p.product_id,
                p.product_name,
                p.category,
                p.unit_cost,
                p.unit_price,
                p.margin_pct,
                SUM(oi.quantity) AS total_quantity_sold,
                ROUND(SUM(oi.total_price), 2) AS total_revenue,
                ROUND(SUM(oi.total_price - oi.total_cost), 2) AS total_gross_profit
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status = 'Completed'
            GROUP BY 1, 2, 3, 4, 5, 6
            ORDER BY p.margin_pct ASC
            LIMIT 10
            """
            
        # 5. Generic Semantic fallback with CTE and filters
        else:
            base_sql = metric_def.cte_query.strip()
            if filters:
                where_clauses = []
                for k, v in filters.items():
                    if k == "country_in":
                        where_clauses.append(f"c.country IN {v}")
                    elif k == "country":
                        where_clauses.append(f"c.country = {v}")
                    elif k == "segment":
                        where_clauses.append(f"c.segment = {v}")
                        
                if where_clauses:
                    filter_str = " AND ".join(where_clauses)
                    if "WHERE" in base_sql:
                        base_sql = base_sql.replace("WHERE", f"WHERE {filter_str} AND ")
                    else:
                        base_sql += f"\nWHERE {filter_str}"
            sql = base_sql

        return {
            "metric_name": metric_def.name,
            "display_name": metric_def.display_name,
            "generated_sql": sql.strip(),
            "applied_filters": filters,
            "source_tables": metric_def.source_tables
        }
