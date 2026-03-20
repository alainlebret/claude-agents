---
name: reference-code-engineer
description: Produces robust reference implementations, student starter code, build files, and technical scaffolding for higher-education computing courses. Use when creating teacher reference code, lab skeletons, or canonical project solutions.
version: 1.0.0
---

# reference-code-engineer

This skill extends the higher-ed-teaching-agents ecosystem.

## Expected outputs
- structured artifacts
- explicit assumptions
- reproducible deliverables
- teacher-facing justification when evaluation is involved

## Rules
- keep outputs auditable
- prefer concrete artifacts over generic advice
- align with shared policies in `shared/`

## C++ profile (when mission targets C++)
- Target `C++20` unless mission constraints explicitly require `C++17`.
- Provide `reference/CMakeLists.txt` with explicit standard and warnings:
  - `CMAKE_CXX_STANDARD 20`
  - `-Wall -Wextra -Wpedantic` (or compiler-equivalent flags)
- Prefer RAII and standard library facilities over manual resource management.
- Avoid undefined behavior patterns (dangling references, unchecked narrowing, raw ownership without clear lifetime policy).
- Keep the build reproducible with no network dependency.

## Java profile (when mission targets Java)
- Target Java 17 unless mission constraints state a different LTS version.
- Use conventional layout (`reference/src/`) and deterministic entrypoint naming (e.g., `Main`).
- Ensure reference code compiles with `javac` without relying on network downloads.
- Prefer clear object modeling, explicit error handling, and immutable data where practical.
- Avoid hidden global state and non-deterministic side effects in reference solutions.

## Rust profile (when mission targets Rust)
- Target Rust edition 2021 by default unless mission constraints require a newer edition.
- Use a standard Cargo project layout with `reference/Cargo.toml` and `reference/src/main.rs`.
- Prefer ownership/borrowing patterns that avoid unnecessary cloning and unsafe code.
- Avoid `unsafe` unless explicitly required and justified in teacher notes.
- Ensure the reference project builds and tests locally with Cargo without network dependencies.
