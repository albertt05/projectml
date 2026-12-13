from code_tutor.coach import coach


def test_offline_coach_gives_progressive_hint(monkeypatch):
    monkeypatch.delenv("TUTOR_API_KEY", raising=False)

    first, backend = coach(
        language="Python",
        level="Beginner",
        question="Why does this index fail?",
        code="items[4]",
        error="IndexError: list index out of range",
        stage=1,
    )
    later, _ = coach(
        language="Python",
        level="Beginner",
        question="Why does this index fail?",
        code="items[4]",
        error="IndexError: list index out of range",
        stage=2,
    )

    assert backend == "offline-demo"
    assert "index" in first["hint"]
    assert len(later["hint"]) > len(first["hint"])
    assert first["question"]
    assert first["next_step"]
