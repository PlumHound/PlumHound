import pytest
from pydantic import ValidationError

from lib.phTaskModel import Task

#HERE
def test_valid_task_builds():
    t = Task(title="X", category="Domain", type="cypher", format="HTML", output="x.html", cypher="MATCH (n) RETURN n")
    assert t.title == "X"
    assert t.type == "cypher"

def test_valid_directives():
    t = Task(title="Report Index", category="System", type="directive", format="HTML", output="index.html", cypher="REPORT-INDEX")
    assert t.type == "directive"

def test_invalid_type_raises():
    with pytest.raises(ValidationError):
        Task(title="X", category="Y", type="banana", format="HTML", output="x.html", cypher="MATCH (n) RETURN n")

def test_missing_cypher_raises():
    with pytest.raises(ValidationError):
        Task(title="X", category="Y", type="cypher", format="HTML", output="x.html")

