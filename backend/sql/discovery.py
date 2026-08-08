import sqlite3
import os
from typing import Dict, List, Any

class SchemaDiscoverer:
    def __init__(self, db_path: str = None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            db_path = os.path.join(base_dir, "database", "ai_bi_copilot.db")
        self.db_path = db_path
        
        # Ensure database file exists
        if not os.path.exists(self.db_path):
            from database.seed import generate_bi_database
            generate_bi_database(self.db_path)

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def discover_schema(self) -> Dict[str, Any]:
        """
        Discovers database tables, column names, data types, and primary key metadata.
        """
        schema_info = {}
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables = [row[0] for row in cursor.fetchall()]
            
            for table in tables:
                cursor.execute(f"PRAGMA table_info({table});")
                cols = cursor.fetchall()
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                row_count = cursor.fetchone()[0]
                
                schema_info[table] = {
                    "row_count": row_count,
                    "columns": [
                        {"cid": c[0], "name": c[1], "type": c[2], "notnull": c[3], "pk": c[5]}
                        for c in cols
                    ]
                }
        return schema_info
