#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>

#define PORT 8080
#define SIZE 8192

void send_response(int fd, int status, const char *message) {
    char response[1024];

    int len = strlen(message);

    snprintf(response, sizeof(response),
        "HTTP/1.1 %d %s\r\n"
        "Content-Length: %d\r\n"
        "Content-Type: text/plain\r\n"
        "Connection: keep-alive\r\n\r\n%s",
        status,
        status == 200 ? "OK" : "Bad Request",
        len, message);

    send(fd, response, strlen(response), 0);
}

void handle_client(int fd) {
    char buffer[SIZE] = {0};
    int total = 0;

    while (1) {
        if (total == 0 || strstr(buffer, "\r\n\r\n") == NULL) {
            int n = recv(fd, buffer + total, SIZE - total - 1, 0);

            if (n <= 0) {
                if (total > 0)
                    send_response(fd, 400, "Incomplete headers");
                break;
            }

            total += n;
            buffer[total] = '\0';
        }

        char *end = strstr(buffer, "\r\n\r\n");

        if (!end) {
            if (total >= SIZE - 1)
                break;
            continue;
        }

        int header_size = end - buffer + 4;
        int content_length = 0;

        char *cl = strstr(buffer, "Content-Length:");

        if (cl)
            sscanf(cl, "Content-Length: %d", &content_length);

        if (content_length < 0 ||
            header_size + content_length >= SIZE) {
            send_response(fd, 400, "Invalid Content-Length");
            break;
        }

        while (total < header_size + content_length) {
            int n = recv(fd, buffer + total,
                         SIZE - total - 1, 0);

            if (n <= 0) {
                send_response(fd, 400,
                    "Truncated body / Content-Length mismatch");
                goto done;
            }

            total += n;
            buffer[total] = '\0';
        }

        printf("[FRAMED OK] HTTP request received successfully\n");

        send_response(fd, 200, "Message framed successfully");

        int remaining = total - header_size - content_length;

        memmove(buffer,
                buffer + header_size + content_length,
                remaining);

        total = remaining;
        buffer[total] = '\0';

        if (total == 0)
            continue;
    }

done:
    close(fd);
}

int main() {
    int server_fd, client_fd;
    struct sockaddr_in address;

    server_fd = socket(AF_INET, SOCK_STREAM, 0);

    int opt = 1;

    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR,
               &opt, sizeof(opt));

    memset(&address, 0, sizeof(address));

    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(PORT);

    bind(server_fd, (struct sockaddr *)&address,
         sizeof(address));

    listen(server_fd, 2);

    printf("Server listening on port %d (Backlog = 2)...\n", PORT);

    while (1) {
        client_fd = accept(server_fd, NULL, NULL);

        if (client_fd >= 0)
            handle_client(client_fd);
    }

    close(server_fd);
    return 0;
}
