import sqlite3 as sql
import json
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import os
import subprocess
import sys

path = 'reports/plumhound.db'
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/tasks")
def get_tasks():
    if not os.path.exists(path):
        return []
    con = sql.connect(path)
    con.row_factory = sql.Row
    rows = con.execute(
        "SELECT id, title, category, severity, count, outfile, format FROM tasks ORDER BY id"
    ).fetchall()
    con.close()
    return [dict(r) for r in rows]

@app.get("/tasks/{task_id}")
def get_details(task_id: int):
    con = sql.connect(path)
    con.row_factory = sql.Row

    task = con.execute(
        "SELECT title, count, severity, columns, cypher FROM tasks WHERE id = ?",(task_id,)
    ).fetchone()
    findings = con.execute(
        "SELECT row_data FROM findings WHERE task_id = ?", (task_id,)
    ).fetchall()
    con.close()
    if task is None:
        return {}

    return {"title": task["title"], "count": task["count"], "severity": task["severity"], "columns": json.loads(task["columns"]), "rows": [json.loads(r["row_data"]) for r in findings], "cypher": task["cypher"]}

@app.post("/run")
def trigger_run():
    cmd = [
        sys.executable, "PlumHound.py",
        "-s", "bolt://localhost:7687",
        "-u", "neo4j",
        "-p", "bloodhoundcommunityedition",
        "-y", "tasks/default.yml",
        "--sql", "reports/plumhound.db",
    ]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if result.returncode == 0:
        return {"status": "success"}
    else:
        return {"status": "error", "detail": result.stderr}
