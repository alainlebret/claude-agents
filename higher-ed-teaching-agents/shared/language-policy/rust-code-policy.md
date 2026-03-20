# Rust Code Policy

## Scope
Use this policy for Rust reference implementations, starter kits, and test harnesses.

## Baseline
- Rust edition: 2021 (default).
- Build and test orchestration via Cargo.

## Engineering rules
- Prefer clear ownership and borrowing over unnecessary cloning.
- Keep error handling explicit (`Result`, meaningful messages) for grading observability.
- Avoid `unsafe` unless explicitly justified by constraints.
- Keep I/O and output contracts stable and documented.

## Reproducibility
- Build and test commands must run without network access.
- Test inputs required for nominal and error paths must be versioned in the repository.

## Validation path
- `cargo build --manifest-path reference/Cargo.toml`
- `cargo test --manifest-path reference/Cargo.toml`
