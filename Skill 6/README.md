# Skill 6 – DNS Resolution and Web Page Load Analysis

## Objective
To trace DNS resolution, examine DNS caching behavior and TTL values, and analyze their effect on web page loading time.

## Technologies Used
- C Programming
- GCC Compiler
- Ubuntu Linux
- DNS Utilities (dig)
- curl

## Implementation
1. DNS resolution using getaddrinfo().
2. Measurement of three DNS lookup times.
3. DNS record and TTL inspection using dig.
4. Observation of TTL changes.
5. Web page loading analysis using curl.

## Compilation
gcc dns_analysis.c -o dns_analysis

## Execution
./dns_analysis

## DNS Testing
dig example.com A +noall +answer

## Web Loading Analysis
curl -o /dev/null -s -w "DNS Lookup: %{time_namelookup}s | Connection: %{time_connect}s | Total Time: %{time_total}s\n" https://example.com

## Result
Successfully implemented DNS resolution, DNS caching and TTL observation, and web page loading time analysis.

## Author
Name: Yamini Katta  
Roll Number: 2520030380  
Section: S-7  
Branch: Computer Science and Engineering  
University: KL University
