from check_quality_gate import validate_command_policy


# ---------------------------------------------------------------------------
# Allowed binaries
# ---------------------------------------------------------------------------

def test_cmake_build_allowed():
    ok, _ = validate_command_policy(["cmake", "--build", "."])
    assert ok


def test_cmake_configure_allowed():
    ok, _ = validate_command_policy(["cmake", "-S", ".", "-B", "build"])
    assert ok


def test_cmake_install_rejected():
    ok, reason = validate_command_policy(["cmake", "--install", "."])
    assert not ok


def test_ctest_with_test_dir_allowed():
    ok, _ = validate_command_policy(["ctest", "--test-dir", "build"])
    assert ok


def test_ctest_without_test_dir_rejected():
    ok, reason = validate_command_policy(["ctest"])
    assert not ok
    assert "test-dir" in reason


def test_javac_with_d_allowed():
    ok, _ = validate_command_policy(["javac", "-d", "out", "Main.java"])
    assert ok


def test_javac_without_d_rejected():
    ok, reason = validate_command_policy(["javac", "Main.java"])
    assert not ok
    assert "-d" in reason


def test_java_with_cp_allowed():
    ok, _ = validate_command_policy(["java", "-cp", "out", "Main"])
    assert ok


def test_java_without_cp_rejected():
    ok, reason = validate_command_policy(["java", "Main"])
    assert not ok
    assert "-cp" in reason


def test_cargo_build_allowed():
    ok, _ = validate_command_policy(["cargo", "build"])
    assert ok


def test_cargo_test_allowed():
    ok, _ = validate_command_policy(["cargo", "test"])
    assert ok


def test_cargo_fmt_allowed():
    ok, _ = validate_command_policy(["cargo", "fmt"])
    assert ok


def test_cargo_clippy_allowed():
    ok, _ = validate_command_policy(["cargo", "clippy"])
    assert ok


def test_cargo_run_rejected():
    ok, reason = validate_command_policy(["cargo", "run"])
    assert not ok


def test_cargo_publish_rejected():
    ok, reason = validate_command_policy(["cargo", "publish"])
    assert not ok


# ---------------------------------------------------------------------------
# Disallowed binaries
# ---------------------------------------------------------------------------

def test_make_rejected():
    ok, reason = validate_command_policy(["make"])
    assert not ok
    assert "not allowed" in reason


def test_bash_rejected():
    ok, reason = validate_command_policy(["bash", "build.sh"])
    assert not ok


def test_python_rejected():
    ok, reason = validate_command_policy(["python3", "script.py"])
    assert not ok


# ---------------------------------------------------------------------------
# Path-based executables rejected
# ---------------------------------------------------------------------------

def test_relative_path_binary_rejected():
    ok, reason = validate_command_policy(["./build.sh"])
    assert not ok
    assert "bare command name" in reason


def test_absolute_path_binary_rejected():
    ok, reason = validate_command_policy(["/usr/bin/cmake", "--build", "."])
    assert not ok
    assert "bare command name" in reason


def test_dotdot_path_binary_rejected():
    ok, reason = validate_command_policy(["../tool"])
    assert not ok
    assert "bare command name" in reason
