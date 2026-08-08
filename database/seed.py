import sqlite3
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_bi_database(db_path: str):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    np.random.seed(42)
    
    # 1. Customers Table
    n_customers = 1500
    customer_ids = [f"CUST_{i:04d}" for i in range(1, n_customers + 1)]
    names = [f"User_{i}" for i in range(1, n_customers + 1)]
    emails = [f"user_{i}@example.com" for i in range(1, n_customers + 1)]
    countries = np.random.choice(["US", "India", "UK", "Germany", "Canada", "Australia"], size=n_customers, p=[0.4, 0.25, 0.15, 0.08, 0.07, 0.05])
    segments = np.random.choice(["Enterprise", "Mid-Market", "SMB"], size=n_customers, p=[0.2, 0.35, 0.45])
    
    start_time = datetime(2025, 1, 1)
    created_dates = [start_time + timedelta(days=int(np.random.randint(0, 500))) for _ in range(n_customers)]
    
    df_customers = pd.DataFrame({
        "customer_id": customer_ids,
        "name": names,
        "email": emails,
        "country": countries,
        "segment": segments,
        "created_at": [d.strftime("%Y-%m-%d") for d in created_dates]
    })
    df_customers.to_sql("customers", conn, if_exists="replace", index=False)
    
    # 2. Products Table
    n_products = 25
    product_ids = [f"PROD_{i:03d}" for i in range(1, n_products + 1)]
    product_names = [
        "Cloud Storage Pro", "Analytics Suite", "Security Shield", "AI Assistant", "CRM Enterprise",
        "API Connector", "Data Warehouse", "ML Platform", "DevOps Tool", "Identity Manager",
        "Billing Engine", "Monitoring Agent", "Email Gateway", "CDN Turbo", "Load Balancer",
        "Database Engine", "Backup Vault", "Search Index", "Workflow Bot", "Notification API",
        "SSO Portal", "Audit Logger", "Metrics Exporter", "Feature Flagger", "Secret Vault"
    ]
    categories = np.random.choice(["Software", "Infrastructure", "Security", "Analytics"], size=n_products)
    costs = np.round(np.random.uniform(10.0, 150.0, size=n_products), 2)
    prices = np.round(costs * np.random.uniform(1.4, 3.5, size=n_products), 2)
    margins = np.round(((prices - costs) / prices) * 100, 2)
    
    # Intentionally lower margins for two specific products for "declining margins" query testing
    prices[0], costs[0] = 100.0, 88.0
    prices[1], costs[1] = 150.0, 135.0
    margins[0] = round(((100 - 88) / 100) * 100, 2)
    margins[1] = round(((150 - 135) / 150) * 100, 2)
    
    df_products = pd.DataFrame({
        "product_id": product_ids,
        "product_name": product_names,
        "category": categories,
        "unit_cost": costs,
        "unit_price": prices,
        "margin_pct": margins
    })
    df_products.to_sql("products", conn, if_exists="replace", index=False)

    # 3. Subscriptions Table
    n_subs = 1800
    sub_ids = [f"SUB_{i:05d}" for i in range(1, n_subs + 1)]
    sub_customers = np.random.choice(customer_ids, size=n_subs)
    plan_types = np.random.choice(["Basic", "Pro", "Enterprise"], size=n_subs, p=[0.5, 0.35, 0.15])
    mrrs = np.where(plan_types == "Basic", 29.0, np.where(plan_types == "Pro", 99.0, 499.0))
    statuses = np.random.choice(["Active", "Churned", "Paused"], size=n_subs, p=[0.7, 0.23, 0.07])
    
    sub_starts = [start_time + timedelta(days=int(np.random.randint(0, 400))) for _ in range(n_subs)]
    sub_churns = [
        (st + timedelta(days=int(np.random.randint(30, 180)))).strftime("%Y-%m-%d") if status == "Churned" else None
        for st, status in zip(sub_starts, statuses)
    ]
    
    df_subs = pd.DataFrame({
        "subscription_id": sub_ids,
        "customer_id": sub_customers,
        "plan_type": plan_types,
        "mrr": mrrs,
        "status": statuses,
        "start_date": [st.strftime("%Y-%m-%d") for st in sub_starts],
        "churn_date": sub_churns
    })
    df_subs.to_sql("subscriptions", conn, if_exists="replace", index=False)

    # 4. Orders & Order Items Tables
    n_orders = 3500
    order_ids = [f"ORD_{i:05d}" for i in range(1, n_orders + 1)]
    order_custs = np.random.choice(customer_ids, size=n_orders)
    order_dates = [start_time + timedelta(days=int(np.random.randint(0, 550))) for _ in range(n_orders)]
    order_countries = [df_customers.loc[df_customers["customer_id"] == c, "country"].values[0] for c in order_custs]
    order_statuses = np.random.choice(["Completed", "Pending", "Cancelled"], size=n_orders, p=[0.88, 0.08, 0.04])
    
    # Generate Order Items
    order_items_list = []
    item_id_counter = 1
    order_totals = []
    
    for o_id, o_date in zip(order_ids, order_dates):
        num_items = np.random.randint(1, 4)
        selected_prods = np.random.choice(n_products, size=num_items, replace=False)
        order_total = 0.0
        
        for p_idx in selected_prods:
            qty = int(np.random.randint(1, 5))
            u_price = float(prices[p_idx])
            u_cost = float(costs[p_idx])
            item_cost = u_cost * qty
            item_price = u_price * qty
            order_total += item_price
            
            order_items_list.append({
                "item_id": f"ITEM_{item_id_counter:06d}",
                "order_id": o_id,
                "product_id": product_ids[p_idx],
                "quantity": qty,
                "unit_price": u_price,
                "unit_cost": u_cost,
                "total_price": round(item_price, 2),
                "total_cost": round(item_cost, 2)
            })
            item_id_counter += 1
            
        order_totals.append(round(order_total, 2))
        
    df_orders = pd.DataFrame({
        "order_id": order_ids,
        "customer_id": order_custs,
        "order_date": [d.strftime("%Y-%m-%d") for d in order_dates],
        "total_amount": order_totals,
        "shipping_country": order_countries,
        "status": order_statuses
    })
    df_orders.to_sql("orders", conn, if_exists="replace", index=False)
    
    df_order_items = pd.DataFrame(order_items_list)
    df_order_items.to_sql("order_items", conn, if_exists="replace", index=False)

    # 5. User Events Table (Conversion & Engagement)
    n_events = 6000
    event_ids = [f"EVT_{i:06d}" for i in range(1, n_events + 1)]
    event_custs = np.random.choice(customer_ids, size=n_events)
    event_types = np.random.choice(["page_view", "dashboard_login", "export_report", "upgrade_click", "support_ticket"], size=n_events, p=[0.4, 0.3, 0.15, 0.1, 0.05])
    event_dates = [start_time + timedelta(days=int(np.random.randint(0, 550))) for _ in range(n_events)]
    session_durations = np.random.randint(10, 1800, size=n_events)
    
    df_events = pd.DataFrame({
        "event_id": event_ids,
        "customer_id": event_custs,
        "event_type": event_types,
        "event_date": [d.strftime("%Y-%m-%d") for d in event_dates],
        "session_duration_sec": session_durations
    })
    df_events.to_sql("user_events", conn, if_exists="replace", index=False)

    # 6. Marketing Campaigns Table
    campaigns = [
        ("CAMP_001", "Google Search Ads Q1", "Paid Search", 25000.0, 450, "2025-01-01"),
        ("CAMP_002", "LinkedIn Enterprise ABM", "Social", 40000.0, 310, "2025-02-01"),
        ("CAMP_003", "YouTube Video Awareness", "Video", 18000.0, 210, "2025-03-01"),
        ("CAMP_004", "SEO Content Sprint", "Organic", 8000.0, 680, "2025-01-15"),
        ("CAMP_005", "Email Retargeting H1", "Email", 5000.0, 520, "2025-04-01")
    ]
    df_campaigns = pd.DataFrame(campaigns, columns=["campaign_id", "campaign_name", "channel", "spend", "conversions", "start_date"])
    df_campaigns.to_sql("marketing_campaigns", conn, if_exists="replace", index=False)

    conn.commit()
    conn.close()
    print(f"Multi-table BI Database successfully generated at: {db_path}")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_db = os.path.join(current_dir, "ai_bi_copilot.db")
    generate_bi_database(target_db)
