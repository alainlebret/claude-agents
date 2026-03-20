# Java Code Policy

## Scope
Use this policy for Java reference implementations, starter kits, and test harnesses.

## Baseline
- Language version: Java 17 (default LTS).
- Compilation baseline: `javac` with deterministic local class output.
- Project layout should remain explicit and simple for grading environments.

## Engineering rules
- Prefer readable OO design with clear responsibilities.
- Handle invalid input explicitly (exceptions or clear error codes/messages).
- Avoid hidden global state and side effects that hinder reproducible grading.
- Keep I/O contracts stable and documented in the statement and test matrix.

## Reproducibility
- Build and validation commands must run without network access.
- Inputs required for nominal and error cases must be versioned in the repository.

## Validation path
- `javac -d reference/build reference/src/Main.java`
- `java -cp reference/build Main <sample-input>`
