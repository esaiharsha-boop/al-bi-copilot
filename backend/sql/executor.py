import sqlite3
import pandas as pd
import time
import os
from typing import Dict, Any, Tuple
from backend.security.sql_guard import SQLSecurityGuard

class SQLExecutor:
    def __init__(self, db_path: str = None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            db_path = os.path.join(base_dir, "database", "ai_bi_copilot.db")
        self.db_path = db_path

    def execute_safe_query(self, sql_query: str, max_rows: int = 10000) -> Tuple[pd.DataFrame, float, List[str]]:
        """
        Validates and executes SQL query safely with execution timing and row caps.
        Returns: (dataframe, execution_time_sec, warnings)
        """
        is_valid, clean_sql, warnings = SQLSecurityGuard.validate_sql(sql_query)
        if not is_valid:
            raise ValueError(f"SQL Validation Error: {clean_sql}")
            
        start_time = time.time()
        conn = sqlite3.connect(self.db_path)
        try:
            df = pd.read_sql_query(clean_sql, conn)
            if len(df) > max_rows:
                df = df.iloc[:max_rows]
                warnings.append(f"Result set capped at {max_rows} rows.")
            exec_time = round(time.time() - start_time, 4)
            return df, exec_time, warnings
        finally:
            conn.close()
