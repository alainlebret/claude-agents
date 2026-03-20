| ID | Description | Input | Expected output | Criterion | Notes |
|----|-------------|-------|-----------------|-----------|-------|
| TJ-01 | Nominal: 3 valid lines | sample.log | `valid_lines=3` | CR-CORE | Nominal path |
| TJ-02 | Edge: empty file | empty file | `valid_lines=0` | CR-CORE | Boundary case |
| TJ-03 | Error: missing argument | no args | usage on stderr, exit 2 | CR-ERR | Error path |
