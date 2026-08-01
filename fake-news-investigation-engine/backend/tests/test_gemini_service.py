from services.gemini_service import extract_json


def test_extract_json_handles_plain_json():
    assert extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_strips_markdown_fences():
    raw = '```json\n{"a": 1, "b": [1, 2]}\n```'
    assert extract_json(raw) == {"a": 1, "b": [1, 2]}


def test_extract_json_handles_surrounding_prose():
    raw = 'Sure, here is the analysis:\n{"a": 1}\nLet me know if you need more.'
    assert extract_json(raw) == {"a": 1}


def test_extract_json_falls_back_gracefully_on_garbage():
    result = extract_json("not json at all")
    assert "error" in result
