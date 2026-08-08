# 📊 AI BI Copilot — Autonomous Business Intelligence Platform

**AI BI Copilot** is a production-quality, enterprise-grade autonomous Business Intelligence engine that converts natural language business questions into validated semantic SQL queries, executes advanced statistical analysis, builds interactive Plotly visual charts, synthesizes evidence-backed business recommendations, and provides evaluation benchmarks and telemetry auditing.

---

## 🏗️ Architecture Overview

```
 Natural Language Question
          │
          ▼
┌───────────────────────────┐
│ 1. Business Intent Agent  ├──────► Maps NL to Semantic Metric Catalog
└─────────┬─────────────────┘       (revenue, margin, churn, LTV, retention)
          │
          ▼
┌───────────────────────────┐
│ 2. SQL Security Guard     ├──────► AST-based SQL Validation & Read-Only Check
└─────────┬─────────────────┘       (Blocks DROP, DELETE, UPDATE, Injection)
          │
          ▼
┌───────────────────────────┐
│ 3. Query Executor         ├──────► Multi-Table Database Query Engine
└─────────┬─────────────────┘       (customers, orders, subscriptions, events)
          │
          ▼
┌───────────────────────────┐
│ 4. Analytics Agent        ├──────► Automated Statistical Reasoning
└─────────┬─────────────────┘       (Welch's t-test, Z-score anomalies, Trend slope)
          │
          ▼
┌───────────────────────────┐
│ 5. Visualization Agent    ├──────► Automated Plotly Spec Selection
└─────────┬─────────────────┘       (Line, Bar, Scatter, Funnel, Heatmap)
          │
          ▼
┌───────────────────────────┐
│ 6. Evidence Insight Agent ├──────► Structured Recommendations & Proof
└─────────┬─────────────────┘       (Key Finding, Magnitude, Comparison, Action)
          │
          ▼
 📊 Interactive Dashboard & SQL Transparency Drawer
```

---

## 🎯 Key Features & Design Engineering

### 1. Semantic Layer (`backend/semantic_layer/`)
Pre-defines standardized metrics and maps natural language aliases to CTE definitions:
- **Revenue**: Total monetary value of completed orders.
- **Gross Margin (%)**: Net revenue retained after item manufacturing costs.
- **Active Users (MAU/DAU)**: Unique customer activity count.
- **Churn Rate (%)**: Subscription cancellation percentages.
- **Conversion Rate (%)**: Marketing lead conversion efficiency.
- **Cohort Retention Rate (%)**: Returning customer retention matrix.
- **Customer Lifetime Value (LTV)**: Lifetime revenue generated per customer segment.

### 2. AST SQL Security Guard (`backend/security/sql_guard.py`)
- Restricts queries to safe read-only `SELECT` and `WITH CTE` statements.
- Blocks destructive DDL/DML operations (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`).
- Enforces single-statement rules to prevent SQL injection and caps row output (max 10,000).

### 3. Automated Statistical Reasoning (`backend/analytics/`)
- **Trend Analysis**: Computes percentage changes and linear regression slope.
- **A/B Hypothesis Testing**: Welch's two-sample t-test with 95% confidence intervals (e.g., India vs US retention).
- **Anomaly Detection**: Z-score outlier detection ($|Z| > 2.0$).

### 4. Automated Visualization (`backend/visualization/`)
- Dynamically selects optimal Plotly charts based on data shape and intent (Line charts for trends, Bar charts for categorical comparisons, Scatter plots for correlations, Funnel charts for conversion).

### 5. 100-Question Evaluation Benchmark (`benchmarks/` & `backend/evaluation/`)
- Evaluates 100 business queries on **SQL Syntax Correctness**, **Execution Success**, **Metric Matching**, **Visualization Selection**, and **Zero-Hallucination Rate**.

### 6. Observability Telemetry (`backend/observability/`)
- Logs query execution metadata (question, validated SQL, latency, row count, statistical method, chart type, errors) for audit logging.

---

## 🚀 Quickstart Guide

### 1. Backend Setup:
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python database/seed.py
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
Interactive Swagger API documentation: `http://localhost:8000/docs`

### 2. Frontend Setup:
```powershell
cd frontend
npm install
npm run dev
```
Interactive UI Dashboard: `http://localhost:3000`

---

## 🐳 Docker Deployment

```powershell
cd docker
docker-compose up --build
```
- **React Dashboard**: `http://localhost:3000`
- **FastAPI Backend**: `http://localhost:8000`
