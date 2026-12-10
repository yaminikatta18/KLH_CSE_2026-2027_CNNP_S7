# Skill-5: TCP Socket Programming and HTTP Message Framing

## Project Overview
This project demonstrates TCP socket programming and HTTP message framing using C language on Ubuntu Linux.

It implements a TCP client-server application to understand how HTTP requests are transmitted, received, and processed over TCP connections.

## Objectives
- Understand TCP socket programming.
- Implement a TCP server and client using C.
- Demonstrate fragmented HTTP headers.
- Implement HTTP pipelining.
- Detect Content-Length mismatches.
- Identify incomplete HTTP headers.

## Technologies Used
- Language: C
- Operating System: Ubuntu Linux
- Compiler: GCC 15.2.0
- Protocol: TCP/IP and HTTP
- Port: 8080

## Project Structure

```text
Skill5_HTTP_Message_Framing/
│
├── server.c
├── client.c
├── server
├── client
├── README.md
├── SKILL_05_TCP_Socket_HTTP_Message_Framing_Report.docx
└── screenshots/
```

## Compilation

Compile the server:

```bash
gcc server.c -o server
```

Compile the client:

```bash
gcc client.c -o client
```

## Execution

### Step 1: Start Server

```bash
./server
```

The server listens on port 8080.

### Step 2: Run Client Tests

Open another terminal and execute:

**Test 1: Fragmented HTTP Header**
```bash
./client 1
```

**Test 2: HTTP Pipelining**
```bash
./client 2
```

**Test 3: Content-Length Mismatch**
```bash
./client 3
```

**Test 4: Incomplete HTTP Headers**
```bash
./client 4
```

## Test Results

| Test Case | Description | Expected Response |
|---|---|---|
| Test 1 | Fragmented HTTP Header | HTTP 200 OK |
| Test 2 | HTTP Pipelining | Two HTTP 200 OK responses |
| Test 3 | Content-Length Mismatch | HTTP 400 Bad Request |
| Test 4 | Incomplete HTTP Headers | HTTP 400 Bad Request |

## Socket Inspection

To check whether the server is listening on port 8080:

```bash
ss -ltnp | grep 8080
```

## Result

Successfully implemented TCP socket communication and HTTP message framing using C. All four test cases were executed successfully.

## Author

**Name:** Yamini Katta  
**Roll Number:** 2520030380  
**Section:** S-7  
**Branch:** Computer Science and Engineering

**University:** KL University
