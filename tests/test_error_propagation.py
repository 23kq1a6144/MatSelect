from agents import literature_agent as lit
from services.errors import report, start_error_scope, end_error_scope


def test_worker_thread_errors_reach_caller(monkeypatch):
    def failing_search(query, limit=10):
        report("OpenAlex", "Rate limit exceeded (HTTP 429)")
        return []

    monkeypatch.setattr(lit, "search_openalex", failing_search)
    errors, token = start_error_scope()
    try:
        lit.retrieve_detailed({"component": "brake disc", "property": "Thermal conductivity"})
    finally:
        end_error_scope(token)
    assert any("OpenAlex" in e for e in errors)
