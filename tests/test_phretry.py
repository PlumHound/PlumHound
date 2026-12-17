import pytest
from neo4j.exceptions import ServiceUnavailable, TransientError

from lib.phRetry import retry_on_tran  # or whatever you named it


def test_retries_then_succeeds():
    attempts = {"n": 0}

    @retry_on_tran(max_attempts=3, delay=0)
    def flaky():
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise ServiceUnavailable("transient")
        return "ok"

    assert flaky() == "ok"
    assert attempts["n"] == 3

def test_exhausts_and_raises():
    @retry_on_tran(max_attempts=3, delay=0)
    def always_fails():
        raise TransientError("persistent")

    with pytest.raises(TransientError):
        always_fails()

def test_non_transient_not_retried():
    attempts = {"n": 0}

    @retry_on_tran(max_attempts=3, delay=0)
    def bad():
        attempts["n"] += 1
        raise ValueError("permanent")

    with pytest.raises(ValueError):
        bad()
    assert attempts["n"] == 1   # only tried once, no retries
