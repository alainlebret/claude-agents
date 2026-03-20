CC=gcc
CFLAGS=-Wall -Wextra -Werror -std=c11 -D_POSIX_C_SOURCE=200809L

all: supervisor

supervisor: supervisor.c
	$(CC) $(CFLAGS) -o supervisor supervisor.c

clean:
	rm -f supervisor exam.log
