#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void write_timestamped(FILE *out, const char *line) {
    time_t now = time(NULL);
    fprintf(out, "%ld %s", (long)now, line);
    if (line[0] != '\0' && line[strlen(line) - 1] != '\n') {
        fputc('\n', out);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s <logfile> <command> [args...]\n", argv[0]);
        return 2;
    }

    FILE *logf = fopen(argv[1], "w");
    if (!logf) {
        fprintf(stderr, "cannot open logfile '%s': %s\n", argv[1], strerror(errno));
        return 3;
    }

    int pfd[2];
    if (pipe(pfd) < 0) {
        fprintf(stderr, "pipe failed: %s\n", strerror(errno));
        fclose(logf);
        return 4;
    }

    pid_t pid = fork();
    if (pid < 0) {
        fprintf(stderr, "fork failed: %s\n", strerror(errno));
        close(pfd[0]);
        close(pfd[1]);
        fclose(logf);
        return 5;
    }

    if (pid == 0) {
        close(pfd[0]);
        if (dup2(pfd[1], STDOUT_FILENO) < 0) {
            fprintf(stderr, "dup2 failed: %s\n", strerror(errno));
            _exit(127);
        }
        close(pfd[1]);
        execvp(argv[2], &argv[2]);
        fprintf(stderr, "execvp failed: %s\n", strerror(errno));
        _exit(127);
    }

    close(pfd[1]);
    FILE *in = fdopen(pfd[0], "r");
    if (!in) {
        fprintf(stderr, "fdopen failed: %s\n", strerror(errno));
        close(pfd[0]);
        fclose(logf);
        return 6;
    }

    char buffer[1024];
    while (fgets(buffer, sizeof buffer, in) != NULL) {
        write_timestamped(logf, buffer);
    }

    fclose(in);
    fflush(logf);
    fclose(logf);

    int status = 0;
    if (waitpid(pid, &status, 0) < 0) {
        fprintf(stderr, "waitpid failed: %s\n", strerror(errno));
        return 7;
    }

    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    return 8;
}
