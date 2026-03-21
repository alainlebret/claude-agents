from pathlib import Path

from check_quality_gate import safe_join


def test_normal_file(tmp_path):
    full, err = safe_join(tmp_path, "statement.md")
    assert err is None
    assert full == (tmp_path / "statement.md").resolve()


def test_nested_path(tmp_path):
    full, err = safe_join(tmp_path, "reference/source.c")
    assert err is None
    assert full is not None
    assert full == (tmp_path / "reference" / "source.c").resolve()


def test_path_traversal_parent(tmp_path):
    full, err = safe_join(tmp_path, "../sibling.txt")
    assert full is None
    assert err is not None
    assert "path traversal rejected" in err


def test_path_traversal_deep(tmp_path):
    full, err = safe_join(tmp_path, "../../etc/passwd")
    assert full is None
    assert err is not None
    assert "path traversal rejected" in err


def test_current_dir_dot(tmp_path):
    full, err = safe_join(tmp_path, ".")
    assert err is None
    assert full == tmp_path.resolve()


def test_file_inside_subdir(tmp_path):
    full, err = safe_join(tmp_path, "tests/test-matrix.md")
    assert err is None
    assert str(tmp_path) in str(full)


def test_error_message_contains_original_path(tmp_path):
    rel = "../../secret"
    _, err = safe_join(tmp_path, rel)
    assert rel in err
