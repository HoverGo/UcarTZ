import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import List, Optional
from enum import Enum

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# CONST
DATABASE_URL = 'incidents.db'

# ENUMS
class IncidentStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"

class IncidentSource(str, Enum):
    OPERATOR = "operator"
    MONITORING = "monitoring"
    PARTNER = "partner"

# PYDANTIC MODELS
class IncidentCreate(BaseModel):
    description: str
    source: IncidentSource

class IncidentUpdateStatus(BaseModel):
    status: IncidentStatus

class IncidentResponse(BaseModel):
    id: int
    description: str
    status: str
    source: str
    created_at: str

# DATABASE MANAGER
class Database:

    def __init__(self, db_url: str = DATABASE_URL):
        self.db_url = db_url
        self.init_db()

    @contextmanager
    def get_conn(self):
        conn = sqlite3.connect(self.db_url)
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self):
        with self.get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'open',
                    source TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            conn.commit()

# INIT
db = Database()
app = FastAPI()


# ENDPOINTS
@app.post("/incidents", response_model=IncidentResponse, status_code=201)
def create_incident(incident: IncidentCreate):
    """Создать новый инцидент"""
    created_at = datetime.utcnow().isoformat()
    status = IncidentStatus.OPEN.value

    with db.get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO incidents (description, status, source, created_at) VALUES (?, ?, ?, ?)",
            (incident.description, status, incident.source.value, created_at)
        )
        incident_id = cursor.lastrowid
        conn.commit()
        
        return {
            "id": incident_id,
            "description": incident.description,
            "status": status,
            "source": incident.source.value,
            "created_at": created_at
        }

@app.get("/incidents", response_model=List[IncidentResponse])
def get_incidents(status: Optional[IncidentStatus] = None):
    """Получить список инцидентов с опциональной фильтрацией по статусу"""
    with db.get_conn() as conn:
        cursor = conn.cursor()

        if status:
            cursor.execute(
                "SELECT id, description, status, source, created_at FROM incidents WHERE status = ? ORDER BY created_at DESC",
                (status.value,)
            )
        else:
            cursor.execute(
                "SELECT id, description, status, source, created_at FROM incidents ORDER BY created_at DESC"
            )
        incidents = cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "description": row[1],
                "status": row[2],
                "source": row[3],
                "created_at": row[4]
            }
            for row in incidents
        ]

@app.patch("/incidents/{incident_id}/status", response_model=IncidentResponse)
def update_incident_status(incident_id: int, status_update: IncidentUpdateStatus):
    """Обновить статус инцидента по id"""
    with db.get_conn() as conn:
        cursor = conn.cursor()
        
        # Проверяем существование инцидента
        cursor.execute("SELECT id FROM incidents WHERE id = ?", (incident_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Incident not found")
        
        # Обновляем статус
        cursor.execute(
            "UPDATE incidents SET status = ? WHERE id = ?",
            (status_update.status.value, incident_id)
        )
        conn.commit()
        
        # Возвращаем обновлённый инцидент
        cursor.execute(
            "SELECT id, description, status, source, created_at FROM incidents WHERE id = ?",
            (incident_id,)
        )
        row = cursor.fetchone()
        
        return {
            "id": row[0],
            "description": row[1],
            "status": row[2],
            "source": row[3],
            "created_at": row[4]
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)