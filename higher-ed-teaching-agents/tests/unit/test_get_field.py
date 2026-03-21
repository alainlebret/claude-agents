from check_quality_gate import get_field


def test_top_level_field():
    val, ok = get_field({"status": "pass"}, "status")
    assert ok
    assert val == "pass"


def test_nested_two_levels():
    val, ok = get_field({"a": {"b": 42}}, "a.b")
    assert ok
    assert val == 42


def test_nested_three_levels():
    val, ok = get_field({"a": {"b": {"c": "deep"}}}, "a.b.c")
    assert ok
    assert val == "deep"


def test_missing_top_level():
    val, ok = get_field({"a": 1}, "b")
    assert not ok


def test_missing_nested():
    val, ok = get_field({"a": {"b": 1}}, "a.c")
    assert not ok


def test_field_value_none():
    val, ok = get_field({"a": None}, "a")
    assert ok
    assert val is None


def test_field_value_false():
    val, ok = get_field({"a": False}, "a")
    assert ok
    assert val is False


def test_field_value_zero():
    val, ok = get_field({"a": 0}, "a")
    assert ok
    assert val == 0


def test_traverse_through_non_dict():
    val, ok = get_field({"a": "string"}, "a.b")
    assert not ok


def test_traverse_through_list():
    val, ok = get_field({"a": [1, 2, 3]}, "a.b")
    assert not ok


def test_empty_object():
    val, ok = get_field({}, "field")
    assert not ok
