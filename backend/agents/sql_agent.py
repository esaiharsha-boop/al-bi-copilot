from typing import Dict, Any, Tuple
import pandas as pd
from backend.sql.executor import SQLExecutor
from backend.security.sql_guard import SQLSecurityGuard

class SQLGenerationAgent:
    def __init__(self):
        self.agent_name = "SQL Generation Agent"
        self.executor = SQLExecutor()

    def process(self, intent_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates SQL query, passes through security guard, and executes query against multi-table database.
        """
        sql_query = intent_output["generated_sql_template"]
        source_tables = intent_output["source_tables"]
        
        # 1. SQL Security Validation
        is_valid, clean_sql, warnings = SQLSecurityGuard.validate_sql(sql_query, allowed_tables=source_tables)
        if not is_valid:
            raise ValueError(f"SQL Guard Security Error: {clean_sql}")

        # 2. Execution
        df, exec_time, exec_warnings = self.executor.execute_safe_query(clean_sql)
        warnings.extend(exec_warnings)

        return {
            "agent": self.agent_name,
            "validated_sql": clean_sql,
            "execution_time_sec": exec_time,
            "row_count": len(df),
            "col_count": len(df.columns),
            "dataframe": df,
            "warnings": warnings,
            "source_tables": source_tables
        }
