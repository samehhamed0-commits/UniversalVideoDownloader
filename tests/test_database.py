from app.database import add_record, get_records, update_record, delete_record

def test_history_roundtrip():
    rid = add_record("Test title", "https://example.com/video", "", "best", "Queued")
    rows = get_records()
    assert any(row[0] == rid for row in rows)
    update_record(rid, "Completed", "/tmp/test.mp4")
    assert any(row[0] == rid and row[5] == "Completed" for row in get_records())
    delete_record(rid)
    assert not any(row[0] == rid for row in get_records())
