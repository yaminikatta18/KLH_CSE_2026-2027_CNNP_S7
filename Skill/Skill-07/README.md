# Skill Lab 7 – I/O Model Comparison and Memory Budget Analysis

**Student:** Yamini Katta  
**Roll Number:** 2520030380  
**Section:** S-7  
**Branch:** Computer Science and Engineering  
**University:** KL University  
**Academic Year:** 2026–2027

## Aim

Compare four TCP server I/O models under a common workload and evaluate memory use, throughput, latency and CPU cost.

## I/O Models

- **fork:** Process per connection.
- **thread:** Thread per connection.
- **select:** Single process using `select()` for I/O multiplexing.
- **epoll:** Single process using Linux `epoll()` for event-driven I/O.

## Files

| File | Purpose |
|---|---|
| `servers.py` | Implements the four TCP echo server models. |
| `loadgen.py` | Generates concurrent client connections and measures request latency. |
| `benchmark.py` | Runs the models and collects memory, CPU, throughput and latency metrics. |
| `average.py` | Calculates averages across the three benchmark runs. |

## Environment

- Ubuntu on Windows Subsystem for Linux 2 (WSL2)
- Python 3.14.4
- Matplotlib 3.10.7
- Project directory: `~/io_models_lab`

## Workload

- TCP echo workload
- 64-byte messages
- Persistent client connections
- 50 ms think time
- Connection counts: 20, 50 and 100
- 100 requests per connection count
- Three benchmark runs

## Run the Experiment

Open Ubuntu/WSL2 and run:

```bash
cd ~/io_models_lab

# Optional: increase the open-file limit
ulimit -n 65536

# Run 1
python3 benchmark.py --conns 20 50 100 --requests 100 --out results_run1 2>&1 | tee output_run1.txt

# Run 2
python3 benchmark.py --conns 20 50 100 --requests 100 --out results_run2 2>&1 | tee output_run2.txt

# Run 3
python3 benchmark.py --conns 20 50 100 --requests 100 --out results_run3 2>&1 | tee output_run3.txt

# Calculate averages
python3 average.py | tee averages.txt
```

## Main Average Results

| Connections | Model | PSS (MB) | Throughput (req/s) | p99 Latency (ms) | CPU (ms/req) |
|---:|---|---:|---:|---:|---:|
| 20 | epoll | 9.17 | 378.83 | 2.37 | 0.06 |
| 20 | fork | 21.93 | 376.37 | 3.31 | 0.10 |
| 20 | select | 9.17 | 382.27 | 1.65 | 0.10 |
| 20 | thread | 9.57 | 374.27 | 3.90 | 0.09 |
| 50 | epoll | 9.18 | 933.13 | 4.24 | 0.04 |
| 50 | fork | 38.41 | 926.
