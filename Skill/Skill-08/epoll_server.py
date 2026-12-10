#!/usr/bin/env python3
"""
epoll_server.py - echo server for studying
    * level-triggered (LT) vs edge-triggered (ET) epoll
    * backpressure (stop reading from a client whose echo we cannot deliver)
    * a classic ET fault that simple tests do not reveal

Options
    --trigger lt|et            epoll mode for client sockets
    --bug none|partial-read    partial-read: in ET mode read only ONCE per event
                               (the fault; harmless in LT mode)
    --backpressure on|off      on: pause reading when the unsent echo data
                               (out-buffer) reaches --high-kb, resume at --low-kb
    --recv-size N              bytes per recv() call
    --high-kb / --low-kb       backpressure watermarks
    --sockbuf-kb N             set SO_SNDBUF/SO_RCVBUF of client sockets (0 = default)

Send SIGUSR1 to the process and it prints one "STAT ..." line.
"""
import argparse
import collections
import select
import signal
import socket
import sys
import os

EPOLLIN, EPOLLOUT = select.EPOLLIN, select.EPOLLOUT
EPOLLET, EPOLLHUP, EPOLLERR = select.EPOLLET, select.EPOLLHUP, select.EPOLLERR


def rss_kb():
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


class Conn:
    __slots__ = ("sock", "out", "out_len", "mask", "paused")

    def __init__(self, sock):
        self.sock = sock
        self.out = collections.deque()   # chunks waiting to be sent
        self.out_len = 0                 # total bytes waiting to be sent
        self.mask = 0                    # events currently registered
        self.paused = False              # True = we stopped reading (backpressure)


class Server:
    def __init__(self, a):
        self.a = a
        self.et = (a.trigger == "et")
        self.drain = self.et and a.bug == "none"   # read until EAGAIN?
        self.bp = (a.backpressure == "on")
        self.high = a.high_kb * 1024
        self.low = a.low_kb * 1024
        self.conns = {}
        self.max_out = 0
        self.pauses = 0
        self.want_stats = False
        self.ep = select.epoll()

        ls = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        ls.bind((a.host, a.port))
        ls.listen(128)
        ls.setblocking(False)
        self.ls = ls
        self.lfd = ls.fileno()
        self.ep.register(self.lfd, EPOLLIN)        # listener: level-triggered

    # ---------------- helpers ----------------
    def interest(self, c):
        m = 0
        if not c.paused:
            m |= EPOLLIN
        if c.out_len:
            m |= EPOLLOUT
        if self.et:
            m |= EPOLLET
        return m

    def update_mask(self, c):
        m = self.interest(c)
        if m != c.mask:
            self.ep.modify(c.sock.fileno(), m)
            c.mask = m

    def close(self, fd):
        c = self.conns.pop(fd, None)
        if c is None:
            return
        try:
            self.ep.unregister(fd)
        except OSError:
            pass
        c.sock.close()

    def accept_all(self):
        while True:                                  # accept until EAGAIN
            try:
                sock, _ = self.ls.accept()
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                return
            sock.setblocking(False)
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            if self.a.sockbuf_kb:
                n = self.a.sockbuf_kb * 1024
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, n)
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, n)
            c = Conn(sock)
            c.mask = self.interest(c)
            self.conns[sock.fileno()] = c
            self.ep.register(sock.fileno(), c.mask)

    # ---------------- sending ----------------
    def flush(self, c):
        """Send as much queued data as the kernel accepts. False = connection dead."""
        while c.out:
            chunk = c.out[0]
            try:
                n = c.sock.send(chunk)
            except BlockingIOError:
                break                                # kernel buffer full (EAGAIN)
            except OSError:
                return False
            c.out_len -= n
            if n < len(chunk):
                c.out[0] = chunk[n:]
                break
            c.out.popleft()
        return True

    # ---------------- receiving ----------------
    def read_some(self, c):
        """Read client data, queue it as echo. False = connection closed/dead."""
        while True:
            if self.bp and c.out_len >= self.high:   # BACKPRESSURE: stop reading
                if not c.paused:
                    c.paused = True
                    self.pauses += 1
                break
            try:
                data = c.sock.recv(self.a.recv_size)
            except BlockingIOError:
                break                                # nothing more to read
            except OSError:
                return False
            if not data:
                return False                         # client closed
            c.out.append(data)
            c.out_len += len(data)
            if c.out_len > self.max_out:
                self.max_out = c.out_len
            if not self.flush(c):
                return False
            if not self.drain:
                break      # LT, or the buggy ET handler: only ONE recv per event
        return True

    def on_writable(self, c):
        alive = self.flush(c)
        if alive and c.paused and c.out_len <= self.low:
            c.paused = False                         # RESUME reading
            alive = self.read_some(c)                # read now: data may already be waiting
        return alive

    # ---------------- main loop ----------------
    def print_stats(self):
        total = sum(c.out_len for c in self.conns.values())
        print(f"STAT conns={len(self.conns)} out_total={total} "
              f"max_out={self.max_out} pauses={self.pauses} rss_kb={rss_kb()}",
              flush=True)
        self.want_stats = False

    def run(self):
        signal.signal(signal.SIGUSR1, lambda *_: setattr(self, "want_stats", True))
        while True:
            events = self.ep.poll(0.1)
            if self.want_stats:
                self.print_stats()
            for fd, ev in events:
                if fd == self.lfd:
                    self.accept_all()
                    continue
                c = self.conns.get(fd)
                if c is None:
                    continue
                alive = True
                if ev & EPOLLIN:
                    alive = self.read_some(c)
                if alive and (ev & EPOLLOUT):
                    alive = self.on_writable(c)
                if alive and (ev & (EPOLLHUP | EPOLLERR)) and not (ev & EPOLLIN):
                    alive = False
                if not alive:
                    self.close(fd)
                    continue
                self.update_mask(c)


def main():
    ap = argparse.ArgumentParser(description="LT/ET epoll echo server")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9000)
    ap.add_argument("--trigger", choices=["lt", "et"], default="lt")
    ap.add_argument("--bug", choices=["none", "partial-read"], default="none")
    ap.add_argument("--backpressure", choices=["on", "off"], default="on")
    ap.add_argument("--recv-size", type=int, default=4096)
    ap.add_argument("--high-kb", type=int, default=256)
    ap.add_argument("--low-kb", type=int, default=64)
    ap.add_argument("--sockbuf-kb", type=int, default=0)
    a = ap.parse_args()
    s = Server(a)
    print(f"READY trigger={a.trigger} bug={a.bug} backpressure={a.backpressure} "
          f"pid={os.getpid()} port={a.port}", flush=True)
    try:
        s.run()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    if not sys.platform.startswith("linux"):
        sys.exit("This lab needs Linux (epoll). Use WSL2 on Windows.")
    main()
