| ID | Description | Input | Expected output | Criterion | Notes |
|----|-------------|-------|-----------------|-----------|-------|
| TC-01 | Nominal: three valid lines | file with 3 lines containing `:` | `valid_lines=3` | CR-CORE | Nominal path |
| TC-02 | Edge: empty file | empty file | `valid_lines=0` | CR-CORE | Boundary case |
| TC-03 | Error: missing argument | no argv[1] | usage on stderr, exit 2 | CR-ERR | Error path |
