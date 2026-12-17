import sqlite3 as sql
import json

def init_db(path: str) -> None:
    con = sql.connect(path)
    curr = con.cursor()
    curr.execute('DROP TABLE IF EXISTS tasks')
    curr.execute('DROP TABLE IF EXISTS findings')
    curr.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT,
            category  TEXT,
            severity  TEXT,
            count     INTEGER,
            outfile   TEXT,
            format    TEXT,
            columns   TEXT,
            cypher    TEXT
        )
    ''')
    curr.execute('''
        CREATE TABLE IF NOT EXISTS findings (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id   INTEGER,
            row_data  TEXT
        )
    ''')
    con.commit()
    con.close()

def save_run(path: str, tasks: list) -> None:
    con = sql.connect(path)
    curr = con.cursor()

    curr.execute('DELETE FROM findings')
    curr.execute('DELETE FROM tasks')

    for t in tasks:
        curr.execute(
            'INSERT INTO tasks (title, category, severity, count, outfile, format, columns, cypher) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (t["title"], t["category"], t["severity"], t["count"],
             t["outfile"], t["format"], json.dumps(t["columns"]), t["cypher"])
        )
        task_id = curr.lastrowid   # the auto-generated id for this task

        for row in t["rows"]:
            curr.execute(
                'INSERT INTO findings (task_id, row_data) VALUES (?, ?)',
                (task_id, json.dumps(row))
            )

    con.commit()
    con.close()