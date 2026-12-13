from code_tutor import api


def test_coach_and_feedback_log_metadata_only(monkeypatch, tmp_path):
    monkeypatch.delenv("TUTOR_API_KEY", raising=False)
    monkeypatch.setattr(api, "LOG_DIR", tmp_path)
    response = api.get_hint(
        api.CoachRequest(
            language="Python",
            level="Beginner",
            question="Why does this fail?",
            code="secret = 'do not save this code'",
            error="IndexError: list index out of range",
            stage=1,
        )
    )

    assert response.backend == "offline-demo"
    request_id = response.request_id
    feedback = api.give_feedback(api.FeedbackRequest(request_id=request_id, rating="helpful"))

    assert feedback == {"status": "recorded"}
    usage_log = (tmp_path / "usage.csv").read_text(encoding="utf-8")
    assert request_id in usage_log
    assert "do not save this code" not in usage_log
    assert "IndexError" not in usage_log
