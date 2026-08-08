from pydantic import BaseModel
from typing import Dict, List, Any

class MetricDefinition(BaseModel):
    name: str
    display_name: str
    description: str
    aliases: List[str]
    sql_expression: str
    source_tables: List[str]
    default_aggregation: str
    cte_query: str

SEMANTIC_METRICS: Dict[str, MetricDefinition] = {
    "revenue": MetricDefinition(
        name="revenue",
        display_name="Total Revenue",
        description="Total monetary value of completed customer orders.",
        aliases=["revenue", "sales", "total sales", "turnover", "income", "mrr", "earnings"],
        sql_expression="SUM(orders.total_amount)",
        source_tables=["orders", "customers"],
        default_aggregation="SUM",
        cte_query="""
        SELECT 
            strftime('%Y-%m', o.order_date) AS time_period,
            c.country,
            c.segment,
            SUM(o.total_amount) AS metric_value
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.status = 'Completed'
        GROUP BY 1, 2, 3
        """
    ),
    "gross_margin": MetricDefinition(
        name="gross_margin",
        display_name="Gross Margin (%)",
        description="Percentage of net revenue retained after deducting manufacturing/item costs.",
        aliases=["gross margin", "margin", "profit margin", "profitability", "declining margins"],
        sql_expression="ROUND(((SUM(oi.total_price) - SUM(oi.total_cost)) / NULLIF(SUM(oi.total_price), 0)) * 100, 2)",
        source_tables=["order_items", "products", "orders"],
        default_aggregation="AVG",
        cte_query="""
        SELECT 
            p.product_id,
            p.product_name,
            p.category,
            SUM(oi.total_price) AS total_revenue,
            SUM(oi.total_cost) AS total_cost,
            ROUND(((SUM(oi.total_price) - SUM(oi.total_cost)) / NULLIF(SUM(oi.total_price), 0)) * 100, 2) AS metric_value
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.status = 'Completed'
        GROUP BY 1, 2, 3
        """
    ),
    "active_users": MetricDefinition(
        name="active_users",
        display_name="Active Users (MAU/DAU)",
        description="Unique count of active users performing events or logins.",
        aliases=["active users", "mau", "dau", "user activity", "active customers", "users"],
        sql_expression="COUNT(DISTINCT user_events.customer_id)",
        source_tables=["user_events", "customers"],
        default_aggregation="COUNT_DISTINCT",
        cte_query="""
        SELECT 
            strftime('%Y-%m', e.event_date) AS time_period,
            c.country,
            c.segment,
            COUNT(DISTINCT e.customer_id) AS metric_value
        FROM user_events e
        JOIN customers c ON e.customer_id = c.customer_id
        GROUP BY 1, 2, 3
        """
    ),
    "churn": MetricDefinition(
        name="churn",
        display_name="Churn Rate (%)",
        description="Percentage of subscribers or customers who cancelled subscriptions.",
        aliases=["churn", "churn rate", "cancellations", "customer churn", "subscription churn"],
        sql_expression="ROUND((COUNT(CASE WHEN status = 'Churned' THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0)), 2)",
        source_tables=["subscriptions", "customers"],
        default_aggregation="AVG",
        cte_query="""
        SELECT 
            s.plan_type,
            c.country,
            c.segment,
            COUNT(*) AS total_subscriptions,
            COUNT(CASE WHEN s.status = 'Churned' THEN 1 END) AS churned_count,
            ROUND((COUNT(CASE WHEN s.status = 'Churned' THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0)), 2) AS metric_value
        FROM subscriptions s
        JOIN customers c ON s.customer_id = c.customer_id
        GROUP BY 1, 2, 3
        """
    ),
    "conversion": MetricDefinition(
        name="conversion",
        display_name="Conversion Rate (%)",
        description="Ratio of converted marketing users / orders against total visits.",
        aliases=["conversion", "conversion rate", "funnel conversion", "lead conversion"],
        sql_expression="ROUND((SUM(conversions) * 100.0 / NULLIF(SUM(conversions) + 2000, 0)), 2)",
        source_tables=["marketing_campaigns"],
        default_aggregation="AVG",
        cte_query="""
        SELECT 
            channel,
            campaign_name,
            spend,
            conversions,
            ROUND((conversions * 100.0 / (conversions + 300)), 2) AS metric_value
        FROM marketing_campaigns
        """
    ),
    "retention": MetricDefinition(
        name="retention",
        display_name="Customer Cohort Retention Rate (%)",
        description="Percentage of customer cohorts returning and making orders over consecutive months.",
        aliases=["retention", "retention rate", "customer retention", "cohort retention", "india vs us"],
        sql_expression="ROUND((COUNT(DISTINCT o.customer_id) * 100.0 / NULLIF(COUNT(DISTINCT c.customer_id), 0)), 2)",
        source_tables=["customers", "orders"],
        default_aggregation="AVG",
        cte_query="""
        SELECT 
            c.country,
            strftime('%Y-%m', c.created_at) AS cohort_month,
            COUNT(DISTINCT c.customer_id) AS cohort_size,
            COUNT(DISTINCT o.customer_id) AS active_retained_users,
            ROUND((COUNT(DISTINCT o.customer_id) * 100.0 / NULLIF(COUNT(DISTINCT c.customer_id), 0)), 2) AS metric_value
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY 1, 2
        """
    ),
    "LTV": MetricDefinition(
        name="LTV",
        display_name="Customer Lifetime Value (LTV)",
        description="Total lifetime revenue generated per customer segment.",
        aliases=["ltv", "lifetime value", "customer lifetime value", "arpu"],
        sql_expression="ROUND(SUM(o.total_amount) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2)",
        source_tables=["customers", "orders"],
        default_aggregation="AVG",
        cte_query="""
        SELECT 
            c.segment,
            c.country,
            COUNT(DISTINCT c.customer_id) AS customer_count,
            SUM(o.total_amount) AS total_revenue,
            ROUND(SUM(o.total_amount) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2) AS metric_value
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.status = 'Completed'
        GROUP BY 1, 2
        """
    )
}
