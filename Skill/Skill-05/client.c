#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>

#define PORT 8080
#define BUFFER_SIZE 4096

void run_test(int test) {
    int sock;
    struct sockaddr_in server;
    char buffer[BUFFER_SIZE];

    sock = socket(AF_INET, SOCK_STREAM, 0);

    if (sock < 0) {
        perror("Socket creation failed");
        return;
    }

    memset(&server, 0, sizeof(server));

    server.sin_family = AF_INET;
    server.sin_port = htons(PORT);
    server.sin_addr.s_addr = inet_addr("127.0.0.1");

    if (connect(sock, (struct sockaddr *)&server,
                sizeof(server)) < 0) {
        perror("Connection failed");
        close(sock);
        return;
    }

    if (test == 1) {
        printf("Test 1: Fragmented HTTP Header\n");

        char *part1 = "POST /submit HTTP/1.1\r\n";
        char *part2 = "Host: localhost\r\n";
        char *part3 =
            "Content-Length: 13\r\n\r\nHello Framing";

        send(sock, part1, strlen(part1), 0);
        usleep(300000);

        send(sock, part2, strlen(part2), 0);
        usleep(300000);

        send(sock, part3, strlen(part3), 0);
    }

    else if (test == 2) {
        printf("Test 2: HTTP Pipelining\n");

        char *request =
            "GET /first HTTP/1.1\r\n"
            "Host: localhost\r\n\r\n"
            "GET /second HTTP/1.1\r\n"
            "Host: localhost\r\n\r\n";

        send(sock, request, strlen(request), 0);
    }

    else if (test == 3) {
        printf("Test 3: Content-Length Mismatch\n");

        char *request =
            "POST /submit HTTP/1.1\r\n"
            "Host: localhost\r\n"
            "Content-Length: 50\r\n\r\n"
            "Short";

        send(sock, request, strlen(request), 0);
    }

    else if (test == 4) {
        printf("Test 4: Incomplete HTTP Headers\n");

        char *request =
            "GET /test HTTP/1.1\r\n"
            "Host: localhost\r\n";

        send(sock, request, strlen(request), 0);
    }

    shutdown(sock, SHUT_WR);

    printf("\nServer Response:\n");

    int n;

    while ((n = recv(sock, buffer,
                     sizeof(buffer) - 1, 0)) > 0) {
        buffer[n] = '\0';
        printf("%s", buffer);
    }

    close(sock);
}

int main(int argc, char *argv[]) {

    if (argc != 2) {
        printf("Usage: ./client <1-4>\n");
        return 1;
    }

    int test = atoi(argv[1]);

    if (test < 1 || test > 4) {
        printf("Invalid test case. Choose 1 to 4.\n");
        return 1;
    }

    run_test(test);

    return 0;
}