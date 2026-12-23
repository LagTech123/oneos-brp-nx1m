/* lmkd_boot.c - run the guest's lmkd with a control socket we create ourselves.
 *
 * Android's init normally creates /dev/socket/lmkd (AF_UNIX, SOCK_SEQPACKET,
 * SO_PASSCRED) and passes the fd to lmkd as ANDROID_SOCKET_lmkd. The guest
 * (ColorOS) has no init, so lmkd exits with "get lmkd control socket failed".
 * This helper does what init would do, then execs lmkd.
 *
 * Usage: lmkd_boot [socket_path] [lmkd_path]
 */
#define _GNU_SOURCE
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/stat.h>
#include <unistd.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <errno.h>

int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "/dev/socket/lmkd";
    const char *lmkd = argc > 2 ? argv[2] : "/system/bin/lmkd";

    int fd = socket(AF_UNIX, SOCK_SEQPACKET | SOCK_CLOEXEC, 0);
    if (fd < 0) { perror("socket"); return 1; }

    int one = 1;
    setsockopt(fd, SOL_SOCKET, SO_PASSCRED, &one, sizeof(one));

    struct sockaddr_un sa;
    memset(&sa, 0, sizeof(sa));
    sa.sun_family = AF_UNIX;
    if (strlen(path) >= sizeof(sa.sun_path)) { fprintf(stderr, "path too long\n"); return 1; }
    strcpy(sa.sun_path, path);

    unlink(path);
    if (bind(fd, (struct sockaddr *)&sa, sizeof(sa)) < 0) { perror("bind"); return 1; }
    /* same as init's "socket lmkd seqpacket+passcred 0660 system system" */
    chown(path, 1000, 1000);
    chmod(path, 0660);
    if (listen(fd, 4) < 0) { perror("listen"); return 1; }

    /* fd must survive execve() */
    fcntl(fd, F_SETFD, 0);
    if (fd == 0) { /* keep it simple: never expected */ }

    char envfd[64];
    snprintf(envfd, sizeof(envfd), "ANDROID_SOCKET_lmkd=%d", fd);
    char *envp[] = {
        envfd,
        "PATH=/system/bin:/system/xbin",
        "ANDROID_ROOT=/system",
        "ANDROID_DATA=/data",
        NULL
    };
    char *args[] = { (char *)lmkd, NULL };
    execve(lmkd, args, envp);
    perror("execve");
    return 1;
}
