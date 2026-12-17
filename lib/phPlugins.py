from importlib.metadata import entry_points
import importlib
from pathlib import Path
import glob
import json
from fastapi import logger
import yaml
from lib.phTaskModel import Task
import logging
def discover_plugins():
    discover = []
    plugins = entry_points(group="plumhound.tasks")
    
    for plug in plugins:
        yml = []
        mod = importlib.import_module(plug.value)
        path = Path(mod.__file__).parent
        for y in glob.glob(f'{path}/*.yml'):
            yml.append(y)
        discover.append((plug.name, yml))
    return discover

def load_yaml(path, verbose):
    tasks = []
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not data:
        return tasks
    for t in data:
        try:
            task = Task(**t)
        except Exception as e:
            logger.error(f"Invalid task skipped: {t.get('title', '?')} - {e}")
            continue
        task_str = json.dumps([task.title, task.format, task.output, task.cypher.strip(), task.category])
        tasks.append(task_str)
    return tasks

def discover_renderers():
    renders = {}
    eps = entry_points(group="plumhound.renderers")
    for ep in eps:
        renders[ep.name] = ep.load()

    return renders

def discover_modules():
    mods = {}
    eps = entry_points(group="plumhound.modules")
    for ep in eps:
        mods[ep.name] = ep.load()

    return mods