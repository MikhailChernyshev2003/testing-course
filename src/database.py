import sqlite3
from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class CalculationRecord:
    id: Optional[int]
    operation: str
    operands: str
    result: float
    timestamp: datetime
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "operation": self.operation,
            "operands": self.operands,
            "result": self.result,
            "timestamp": self.timestamp.isoformat()
        }


class Database:
    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
    
    def connect(self) -> None:
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
    
    def disconnect(self) -> None:
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def init_schema(self) -> None:
        if not self.connection:
            raise RuntimeError("База данных не подключена")
        
        cursor = self.connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation TEXT NOT NULL,
                operands TEXT NOT NULL,
                result REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        self.connection.commit()
    
    def get_connection(self) -> sqlite3.Connection:
        if not self.connection:
            raise RuntimeError("База данных не подключена")
        return self.connection


class CalculationRepository:
    def __init__(self, database: Database):
        self.database = database
    
    def save(self, record: CalculationRecord) -> CalculationRecord:
        conn = self.database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO calculations (operation, operands, result, timestamp)
            VALUES (?, ?, ?, ?)
        """, (record.operation, record.operands, record.result, record.timestamp.isoformat()))
        
        conn.commit()
        record.id = cursor.lastrowid
        return record
    
    def get_by_id(self, record_id: int) -> Optional[CalculationRecord]:
        conn = self.database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM calculations WHERE id = ?", (record_id,))
        row = cursor.fetchone()
        
        if row:
            return CalculationRecord(
                id=row["id"],
                operation=row["operation"],
                operands=row["operands"],
                result=row["result"],
                timestamp=datetime.fromisoformat(row["timestamp"])
            )
        return None
    
    def get_all(self) -> List[CalculationRecord]:
        conn = self.database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM calculations ORDER BY timestamp DESC")
        rows = cursor.fetchall()
        
        return [
            CalculationRecord(
                id=row["id"],
                operation=row["operation"],
                operands=row["operands"],
                result=row["result"],
                timestamp=datetime.fromisoformat(row["timestamp"])
            )
            for row in rows
        ]
    
    def get_by_operation(self, operation: str) -> List[CalculationRecord]:
        conn = self.database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM calculations WHERE operation = ? ORDER BY timestamp DESC",
            (operation,)
        )
        rows = cursor.fetchall()
        
        return [
            CalculationRecord(
                id=row["id"],
                operation=row["operation"],
                operands=row["operands"],
                result=row["result"],
                timestamp=datetime.fromisoformat(row["timestamp"])
            )
            for row in rows
        ]
    
    def delete_all(self) -> int:
        conn = self.database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM calculations")
        deleted_count = cursor.rowcount
        conn.commit()
        
        return deleted_count
    
    def count(self) -> int:
        conn = self.database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) as cnt FROM calculations")
        row = cursor.fetchone()
        
        return row["cnt"]
