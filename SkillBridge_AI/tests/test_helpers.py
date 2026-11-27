from skillbridge.utils.helpers import score_answers, topic_summary

def test_score_and_topic_summary():
    qs = [
        {"id":"a","topic":"Python","question":"Q1","options":["x"],"answer":"x","explanation":"e"},
        {"id":"b","topic":"SQL","question":"Q2","options":["x"],"answer":"y","explanation":"e"},
    ]
    result = score_answers(qs, {"a":"x","b":"x"})
    assert result["score"] == 1
    assert result["total"] == 2
    assert result["percentage"] == 50.0
    summary = topic_summary(result["rows"])
    assert summary["Python"]["accuracy"] == 100.0
    assert summary["SQL"]["accuracy"] == 0.0
