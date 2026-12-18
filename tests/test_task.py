from pathlib import Path

import pytest
import yaml

from lib.phTaskModel import Task

TASKS_DIR = Path(__file__).parent.parent / "tasks"


def collect_tasks():
    tasks = []
    for yml_file in TASKS_DIR.glob("*.yml"):
        with open(yml_file, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if not data:
            continue
        for task in data:
            tasks.append((yml_file.name, task))
    return tasks

@pytest.mark.parametrize("filename,task", collect_tasks())
def test_task_valid(filename, task):
    Task(**task)
