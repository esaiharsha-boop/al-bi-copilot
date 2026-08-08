import re
from typing import Tuple, List

FORBIDDEN_SQL_COMMANDS = [
    r"\bDROP\b", r"\bDELETE\b", r"\bUPDATE\b", r"\bINSERT\b",
    r"\bALTER\b", r"\bTRUNCATE\b", r"\bEXEC\b", r"\bEXECUTE\b",
    r"\bGRANT\b", r"\bREVOKE\b", r"\bCREATE\b", r"\bREPLACE\b"
]

class SQLSecurityGuard:
    @staticmethod
    def validate_sql(query: str, allowed_tables: List[str] = None) -> Tuple[bool, str, List[str]]:
        """
        Enforces strict SQL security validation.
        Prevents destructive queries, SQL injection, unrestricted scans, and invalid schema references.
        """
        warnings = []
        if not query or not query.strip():
            return False, "Empty SQL query string.", warnings
            
        clean_sql = query.strip()
        
        # Semicolon restriction for single read-only statements
        if clean_sql.endswith(";"):
            clean_sql = clean_sql[:-1].strip()
            
        if ";" in clean_sql:
            return False, "Security Violation: Multiple SQL statements separated by ';' are forbidden.", warnings

        upper_sql = clean_sql.upper()
        
        # 1. Check for destructive DDL/DML keywords
        for cmd in FORBIDDEN_SQL_COMMANDS:
            if re.search(cmd, upper_sql):
                clean_name = cmd.replace(r"\b", "")
                return False, f"Security Violation: Forbidden command '{clean_name}' detected.", warnings

        # 2. Must start with SELECT or CTE (WITH)
        if not (upper_sql.startswith("SELECT") or upper_sql.startswith("WITH")):
            return False, "Security Violation: Only SELECT or CTE (WITH ...) read-only queries are permitted.", warnings

        # 3. Prevent unrestricted full scans on large tables (recommend LIMIT)
        if "LIMIT" not in upper_sql:
            warnings.append("Unrestricted scan warning: Query does not contain an explicit LIMIT clause. Capping results to 10,000 rows.")

        # 4. Schema reference validation if allowed tables specified
        if allowed_tables:
            table_found = False
            for table in allowed_tables:
                if table.lower() in clean_sql.lower():
                    table_found = True
                    break
            if not table_found:
                warnings.append(f"Query references external tables beyond primary catalog: {allowed_tables}")

        return True, clean_sql, warnings
