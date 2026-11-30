
# Skill Experiment 3 — Queueing Curve, Buffer Analysis and Little's Law

## 1. Aim

To identify the queueing threshold (knee point), study the effect of buffer size on packet loss and delay, and experimentally validate Little's Law.

## 2. Tools and Technologies Used

- Ubuntu on WSL2
- Linux Network Namespaces
- iproute2 and Traffic Control (`tc`)
- iPerf3
- Ping

The experiment was implemented using three network namespaces on a single laptop instead of three physical systems.

## 3. Network Topology

```text
Sender Namespace          Router Namespace          Receiver Namespace

10.0.1.2/24  ----------  10.0.1.1/24
                              |
                         Bottleneck
                           5 Mbps
                              |
                         10.0.2.1/24  ----------  10.0.2.2/24
```

### IP Address Configuration

| Device | Interface | IP Address |
|---|---|---|
| Sender | s0 | 10.0.1.2/24 |
| Router | rs0 | 10.0.1.1/24 |
| Router | rr0 | 10.0.2.1/24 |
| Receiver | c0 | 10.0.2.2/24 |

## 4. Important Commands

### Start the iPerf3 receiver

```bash
sudo ip netns exec receiver iperf3 -s
```

### Configure the 5 Mbps bottleneck

```bash
sudo ip netns exec router tc qdisc replace dev rr0 root tbf rate 5mbit burst 32kb limit 64kb
```

### Generate UDP traffic

```bash
sudo ip netns exec sender iperf3 -c 10.0.2.2 -u -b 10M -l 1200 -t 30 -i 1
```

### Measure network delay

```bash
sudo ip netns exec sender ping -c 30 10.0.2.2
```

### Check queue statistics

```bash
sudo ip netns exec router tc -s qdisc show dev rr0
```

## 5. Part A — Queueing Threshold / Knee Point

UDP traffic was generated at different offered rates while the router bottleneck was configured for 5 Mbps.

| Offered Traffic | Received Throughput | Packet Loss |
|---|---|---|
| 1 Mbps | 1.00 Mbps | 0% |
| 2 Mbps | 2.00 Mbps | 0% |
| 4 Mbps | 4.00 Mbps | 0% |
| 5 Mbps | 4.84 Mbps | 2.9% |
| 7 Mbps | 4.84 Mbps | 31% |
| 10 Mbps | 4.84 Mbps | 51% |

### Observation

Throughput increased as the offered traffic increased until it approached the bottleneck capacity.

After approximately 5 Mbps, throughput remained around 4.84 Mbps while packet loss increased significantly.

This indicates the knee point near the bottleneck capacity.

## 6. Part B — Buffer Size Analysis

The 10 Mbps UDP traffic test was repeated using three different buffer sizes.

| Measurement | 16 KB | 64 KB | 256 KB |
|---|---:|---:|---:|
| Received Throughput | 4.84 Mbps | 4.84 Mbps | 4.84 Mbps |
| UDP Packet Loss | 52% | 51% | 51% |
| Average Ping RTT | 24.818 ms | 102.385 ms | 238.307 ms |
| Estimated Queueing Delay | 24.749 ms | 102.316 ms | 238.238 ms |

Baseline RTT = 0.069 ms.

### Queueing Delay Calculation

Queueing delay was estimated using:

```text
W = Loaded Average RTT - Baseline RTT
```

For the 256 KB buffer:

```text
W = 238.307 - 0.069
W = 238.238 ms
W = 0.238238 seconds
```

### Observation

- The 16 KB buffer produced a lower measured delay.
- The 64 KB buffer produced a higher measured delay.
- The 256 KB buffer produced the highest measured delay.
- Throughput remained approximately 4.84 Mbps for all three buffer sizes.

This demonstrates the effect of bufferbloat, where larger queues can increase packet waiting time and network latency.

Note: These are individual experimental observations. RTT measurements varied between runs.

## 7. Part C — Little's Law

Little's Law is:

```text
L = λ × W
```

Where:

- L = Average number of packets in the queue
- λ = Packet arrival rate (packets/second)
- W = Average time spent in the queue (seconds)

### Packet Arrival Rate for 256 KB

Previous 64 KB qdisc statistics:

- Sent packets = 113111

Final 256 KB qdisc statistics:

- Sent packets = 128478

Packets transmitted during the 256 KB experiment:

```text
128478 - 113111 = 15367 packets
```

Test duration = 30 seconds.

```text
λ = 15367 / 30
λ = 512.23 packets/second
```

### Little's Law Calculation

For the 256 KB buffer:

```text
L = λ × W

L = 512.23 × 0.238238

L ≈ 122.07 packets
```

### Little's Law Observation Table

| Buffer Size | Approx. λ (packets/sec) | W (seconds) | Estimated L (packets) |
|---|---:|---:|---:|
| 16 KB | 504 | 0.024749 | 12.5 |
| 64 KB | 505.3 | 0.102316 | 51.7 |
| 256 KB | 512.23 | 0.238238 | 122.07 |

### Measurement Limitations

These are approximate estimates.

- Queueing delay was estimated using the difference between loaded and baseline RTT.
- The 256 KB ping experiment had 53.33% ping packet loss, with only 14 replies out of 30 probes.
- The final `tc` backlog was zero, but this only represents the queue at the instant of inspection.
- A direct average queue-length measurement would require repeatedly sampling the backlog during traffic.

Therefore, the calculated L values are estimates and should not be treated as directly measured average queue lengths.

## 8. Final Queue Statistics — 256 KB

```text
Rate       : 5 Mbit
Burst      : 32 KB
Buffer     : 256 KB
Sent       : 128478 packets
Dropped    : 87441 packets
Overlimits : 400106
Backlog    : 0 packets
```

## 9. Overall Conclusion

1. The 5 Mbps bottleneck limited the received throughput to approximately 4.84 Mbps.
2. When offered traffic exceeded the bottleneck capacity, packet loss increased.
3. Increasing buffer size did not significantly improve throughput.
4. Larger buffers were associated with increased network delay.
5. The experiment demonstrated queueing behavior, the knee point, bufferbloat, and the application of Little's Law.

## 10. Viva Questions and Answers

**1. What is a bottleneck?**

A bottleneck is a network link or device that limits the maximum throughput.

**2. What is queueing delay?**

It is the time a packet waits in a queue before transmission.

**3. What is a buffer?**

A buffer is temporary memory used to store packets waiting to be transmitted or processed.

**4. What is buffer overflow?**

Buffer overflow occurs when packets arrive while the queue is full, causing packets to be dropped.

**5. What is bufferbloat?**

Bufferbloat is excessive network latency caused by large queues holding too many packets.

**6. What is throughput?**

Throughput is the amount of data successfully delivered per unit of time.

**7. What is the knee point?**

It is the region where increasing offered traffic no longer increases throughput significantly, while delay and packet loss increase.

**8. State Little's Law.**

Little's Law is:

```text
L = λ × W
```

**9. What is iPerf3 used for?**

iPerf3 is used to generate network traffic and measure throughput, packet loss, and jitter.

**10. What is the purpose of `tc`?**

`tc` is used to configure and inspect Linux traffic-control queues and bandwidth limits.
