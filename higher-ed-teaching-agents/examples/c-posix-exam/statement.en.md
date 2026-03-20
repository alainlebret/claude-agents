# Machine Exam — C/POSIX Logger Supervisor

You must implement a program `supervisor` that launches a child process, captures its standard output through a pipe, prefixes each line with a timestamp, and writes the result to a log file.

## Required files
- `supervisor.c`
- `Makefile`

## Required behavior
- `./supervisor <logfile> <command> [args...]`
- create a child process with `fork`
- redirect child standard output to a pipe
- read the pipe line by line on the parent side
- prefix each line with a timestamp in seconds
- write formatted lines to `<logfile>`
- return the child exit status when it exits normally
- report system call failures on `stderr`

## Forbidden simplifications
- no shell wrapper
- no `system()`
- no waiting loop that bypasses pipe reading
