# Skill 09 -- TCP State Machine, Sequence Numbers and Reassembler

## Aim

Implement and analyze TCP connection states, sequence-number handling,
and out-of-order segment reassembly in C. Verify the custom TCP stack by
communicating with the Linux TCP implementation through a TUN interface.

## Environment

-   Ubuntu 26.04 LTS on WSL2
-   GCC 15.2.0
-   `/dev/net/tun`
-   Netcat OpenBSD
-   Source file: `tcp9.c`
-   Working directory: `~/tcp_lab`

## Network Setup

The Linux host uses `10.0.0.1/24` on `tun0`. The custom TCP program
responds as `10.0.0.2`.

``` bash
sudo ip tuntap add dev tun0 mode tun user $USER
sudo ip addr add 10.0.0.1/24 dev tun0
sudo ip link set tun0 up
ip addr show tun0
```

If `tun0` already exists, do not add it again. Ensure `10.0.0.2/24` is
**not** assigned to `tun0`; the route to `10.0.0.2` should use `tun0`
with source `10.0.0.1`.

## Compile

``` bash
cd ~/tcp_lab
gcc -Wall -o tcp9 tcp9.c
```

## Test 1 -- Reassembler

``` bash
./tcp9 selftest
```

Expected checks: - Out-of-order segments are buffered until the missing
bytes arrive. - `HELLOWORLD!!!` is delivered as 13 bytes. - A duplicate
segment delivers 0 new bytes. - The overlap test delivers only `cd`. -
Final `rcv_nxt` is `1015`.

## Test 2 -- Handshake and Echo

Terminal 1:

``` bash
cd ~/tcp_lab
./tcp9
```

Terminal 2:

``` bash
nc -v 10.0.0.2 8080
```

Enter `hello` and `hi`. The client should receive:

``` text
echo: hello
echo: hi
```

The server log should show `LISTEN`, `SYN_RCVD`, and `ESTABLISHED`,
followed by received data and echo transmissions.

## Test 3 -- Connection Close

Press `Ctrl+C` in the Netcat terminal. The server should: 1. Receive and
acknowledge FIN. 2. Send its FIN and enter `LAST_ACK`. 3. Receive the
final ACK. 4. Report the connection closed and return to `LISTEN`.

## Results

  Experiment                               Result
  ---------------------------------------- --------
  Out-of-order reassembly                  PASS
  Duplicate handling                       PASS
  Overlap handling                         PASS
  TCP three-way handshake                  PASS
  Echo communication                       PASS
  FIN / LAST_ACK / LISTEN close sequence   PASS

## Conclusion

The reassembler and TCP state-machine tests completed successfully. The
implementation demonstrated in-order data delivery, duplicate and
overlap handling, a successful TCP handshake, echo communication, and
clean connection closure.

## Report

See `Skill_09_Report.pdf` for the detailed report and actual experiment
screenshots.
