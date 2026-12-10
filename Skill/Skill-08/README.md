# Skill 08 – Epoll-Based Network Server

## 1. Overview

This skill demonstrates the implementation of an Epoll-based network server using Python. It explores efficient I/O multiplexing and handling multiple client connections using the Epoll mechanism.

The implementation demonstrates Level-Triggered (LT) and Edge-Triggered (ET) modes, non-blocking I/O, and backpressure handling.

## 2. Objectives

- Understand I/O multiplexing using Epoll.
- Implement a non-blocking network server.
- Understand Level-Triggered (LT) and Edge-Triggered (ET) mechanisms.
- Handle multiple client connections efficiently.
- Study backpressure and buffer management.
- Analyze network server performance.

## 3. Technologies Used

- Programming Language: Python
- Operating System: Ubuntu Linux (WSL2)
- I/O Multiplexing: Epoll
- Networking: TCP Sockets

## 4. Files Included

| File | Description |
|---|---|
| `epoll_server.py` | Epoll-based network server implementation |
| `lab_tests.py` | Test cases for server functionality |
| `my_output.txt` | Experimental output and test results |

## 5. Concepts Covered

### A. I/O Multiplexing
Allows a server to monitor multiple file descriptors and handle multiple client connections efficiently.

### B. Epoll
An I/O event notification mechanism in Linux that monitors multiple file descriptors for events such as reading and writing.

### C. Level-Triggered (LT) Mode
Epoll continues notifying the application while a file descriptor remains ready for the requested operation.

### D. Edge-Triggered (ET) Mode
Epoll notifies the application when the state of a file descriptor changes. The application should read or write until it receives `EAGAIN` or `EWOULDBLOCK`.

### E. Non-Blocking I/O
Allows socket operations to return immediately instead of waiting for an operation to complete.

### F. Backpressure
A mechanism for controlling data flow when the receiver cannot process incoming data quickly enough.

## 6. Implementation

The project contains:

1. An Epoll-based TCP server.
2. Non-blocking socket communication.
3. Level-Triggered and Edge-Triggered event handling.
4. Backpressure management.
5. Automated test cases.

## 7. Execution Steps

Navigate to the Skill 08 directory:

```bash
cd Skill/Skill-08
```

Run the server:

```bash
python3 epoll_server.py
```

Run the test program:

```bash
python3 lab_tests.py
```

## 8. Expected Results

The implementation demonstrates:

- Handling multiple client connections.
- Monitoring socket events using Epoll.
- Comparing LT and ET behavior.
- Managing non-blocking socket operations.
- Handling backpressure during high data transfer.

Refer to `my_output.txt` for the recorded experimental results.

## 9. Learning Outcomes

After completing this skill, we understand:

- How Epoll works in Linux.
- How to implement non-blocking network communication.
- Differences between LT and ET modes.
- How to handle multiple connections.
- How backpressure affects network performance.

## 10. Conclusion

This skill demonstrates how Epoll can be used to build efficient network servers in Linux. It provides practical experience with I/O multiplexing, non-blocking sockets, event-driven programming, and backpressure management.
