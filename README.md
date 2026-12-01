# Skill Lab 7 – I/O Model Comparison and Memory Budget Analysis

**Student:** Yamini Katta  
**Roll Number:** 2520030380  
**Section:** S-7  
**Branch:** Computer Science and Engineering  
**University:** KL University  
**Academic Year:** 2026–2027

## Aim

Compare four TCP server I/O models under a common workload and evaluate memory use, throughput, latency and CPU cost.

## I/O models

- **fork:** process per connection.
- **thread:** thread per connection.
- **select:** single process using `select()` for I/O multiplexing.
- **epoll:** single process using Linux `epoll()` for event-driven I/O.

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

## Run the experiment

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

# Calculate averages across the three runs
python3 average.py | tee averages.txt
```

## Main average results

| Connections | Model | PSS (MB) | Throughput (req/s) | p99 latency (ms) | CPU (ms/req) |
|---:|---|---:|---:|---:|---:|
| 20 | epoll | 9.17 | 378.83 | 2.37 | 0.06 |
| 20 | fork | 21.93 | 376.37 | 3.31 | 0.10 |
| 20 | select | 9.17 | 382.27 | 1.65 | 0.10 |
| 20 | thread | 9.57 | 374.27 | 3.90 | 0.09 |
| 50 | epoll | 9.18 | 933.13 | 4.24 | 0.04 |
| 50 | fork | 38.41 | 926.03 | 4.06 | 0.08 |
| 50 | select | 9.18 | 949.57 | 2.66 | 0.06 |
| 50 | thread | 10.21 | 917.10 | 4.24 | 0.08 |
| 100 | epoll | 9.18 | 1845.47 | 5.01 | 0.03 |
| 100 | fork | 65.77 | 1822.83 | 6.82 | 0.07 |
| 100 | select | 9.18 | 1890.27 | 2.87 | 0.06 |
| 100 | thread | 11.24 | 1818.00 | 5.51 | 0.07 |

## Conclusion

For the measured workload, `select` achieved the highest average throughput at all three connection counts and the lowest p99 latency at 100 connections. `epoll` had the lowest CPU cost per request at 100 connections. `select` and `epoll` maintained almost constant PSS (about 9.18 MB at 100 connections), while `fork` used the most memory (65.77 MB). These results describe this specific WSL2 environment and workload.

## Output files

Each benchmark run produces a CSV and JSON result file, along with a captured terminal log:

- `results_run1.csv`, `results_run1.json`, `output_run1.txt`
- `results_run2.csv`, `results_run2.json`, `output_run2.txt`
- `results_run3.csv`, `results_run3.json`, `output_run3.txt`
- `averages.txt`

The final submission deliverables are the Skill 7 PDF report and this `README.md`.
