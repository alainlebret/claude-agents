# C++ Code Policy

## Scope
Use this policy for C++ reference implementations, starter kits, and test harnesses.

## Baseline
- Language standard: `C++20` (default) or `C++17` when mission constraints require it.
- Build system: CMake.
- Minimum warning profile: `-Wall -Wextra -Wpedantic` (or equivalent per compiler).

## Engineering rules
- Prefer RAII for resource management.
- Prefer standard containers/algorithms over custom low-level memory handling.
- Keep ownership explicit; avoid ambiguous raw-pointer ownership.
- Avoid undefined behavior and implementation-defined assumptions unless explicitly justified.

## Reproducibility
- Build and tests must run without network access.
- Commands should be executable from repository root with deterministic output.

## Validation path
- `cmake -S reference -B reference/build`
- `cmake --build reference/build`
- `ctest --test-dir reference/build --output-on-failure`
