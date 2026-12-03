# Set 7 - Iterative Echo Server and Client (TCP)

## Question
> a) Write an Iterative Echo Server and Client program using TCP sockets.
> b) Execute and explain the output of any two or more of: `netstat -an` (or `ss -tan`), `telnet <server IP> <port>`, `ping <server IP>`

## Part (a): Program

Files: `client.py`, `server.py`

**Iterative server:** one loop and one client at a time. `socket() → bind() → listen() → [accept() → recv/send until client closes → close()] → back to accept()`. Other clients wait in the listen backlog until the current one finishes.

**Client:** `socket() → connect() → send()/recv() → close()`. It sends 4 hardcoded messages and prints each echo.

### How to run

```
# Terminal 1
python3 server.py

# Terminal 2
python3 client.py
```
To use two machines, pass the server IP: `python3 client.py 192.168.1.10`.

### Output (server terminal)
```
Iterative TCP echo server listening on port 5007
Connected to ('127.0.0.1', 50014)
Received from ('127.0.0.1', 50014) : Hello
Received from ('127.0.0.1', 50014) : Computer Networks
Received from ('127.0.0.1', 50014) : TCP echo test
Received from ('127.0.0.1', 50014) : bye
Connection closed with ('127.0.0.1', 50014)
```

### Output (client terminal)
```
Connected to server 127.0.0.1 5007
Sent: Hello | Echo: Hello
Sent: Computer Networks | Echo: Computer Networks
Sent: TCP echo test | Echo: TCP echo test
Sent: bye | Echo: bye
```

---

## Part (b): Commands

### `netstat -an` / `ss -tan` while the echo server is running
`-t` TCP only, `-a` all, `-n` numeric. Start `server.py`, then run the command in another terminal; then start a client and run it again.

Only the server running:
```
$ ss -tan | grep 5007
LISTEN   0   5          0.0.0.0:5007        0.0.0.0:*
```
While a client is connected:
```
$ ss -tan | grep 5007
LISTEN   0   5          0.0.0.0:5007        0.0.0.0:*
ESTAB    0   0        127.0.0.1:5007      127.0.0.1:45822
ESTAB    0   0        127.0.0.1:45822     127.0.0.1:5007
```
Just after the client exits:
```
$ ss -tan | grep 5007
LISTEN     0   5        0.0.0.0:5007        0.0.0.0:*
TIME-WAIT  0   0      127.0.0.1:45822     127.0.0.1:5007
```
The same with netstat:
```
$ netstat -an | grep 5007
tcp   0   0 0.0.0.0:5007        0.0.0.0:*           LISTEN
tcp   0   0 127.0.0.1:5007      127.0.0.1:45822     ESTABLISHED
tcp   0   0 127.0.0.1:45822     127.0.0.1:5007      ESTABLISHED
```

| What you see | Explanation |
|---|---|
| `LISTEN 0.0.0.0:5007` | Server socket after `bind()` + `listen()`; accepts on all interfaces |
| `Send-Q 5` on the LISTEN line | Backlog from `listen(5)` |
| Two `ESTAB` lines | One TCP connection has two sockets: server side (port 5007) and client side (ephemeral port such as 45822, chosen by the OS) |
| `TIME-WAIT` | The client closed first, so its side waits 2×MSL before the port is freed |
| `Recv-Q`/`Send-Q` | 0 means no data stuck in buffers |

Other TCP states: `SYN-SENT`, `SYN-RECV` (handshake), `FIN-WAIT-1/2`, `CLOSE-WAIT`, `LAST-ACK` (closing).

### `telnet <server IP> <port>`
Opens a raw TCP connection to any port. It makes a handy **manual client** for testing our echo server: whatever you type is sent, and the server echoes it back.

Start `server.py`, then:
```
$ telnet 127.0.0.1 5007
Trying 127.0.0.1...
Connected to 127.0.0.1.
Escape character is '^]'.
hello
hello
networks lab
networks lab
^]
telnet> quit
Connection closed.
```
Server terminal shows:
```
Connected to ('127.0.0.1', 51234)
Received from ('127.0.0.1', 51234) : hello
Received from ('127.0.0.1', 51234) : networks lab
```

| Output | Meaning |
|---|---|
| `Trying 127.0.0.1...` | Sending SYN (TCP 3-way handshake) |
| `Connected to ...` | Handshake complete; connection ESTABLISHED |
| `Escape character is '^]'` | Press Ctrl+] then type `quit` to close |
| Each line printed twice | First is your typing (local echo), second is the server's echo reply |
| `Connection refused` | Nothing listening on that port (server not running, or wrong port); the host answered with RST |
| Hangs on `Trying...` then times out | Host unreachable or a firewall drops packets |

Notes: telnet sends text **unencrypted** (port 23 was used for remote login; SSH replaced it). The line may arrive with `\r\n` at the end because telnet sends CR+LF. Telnet uses TCP only, so it cannot test the UDP servers; use `nc -u <ip> <port>` for those. If telnet is not installed: `sudo apt install telnet`, or use `nc <ip> 5007`.

### `ping <destination IP>`
Sends ICMP **Echo Request** packets and waits for ICMP **Echo Reply**. Tests whether a host is reachable and measures round-trip time. On Linux it runs until **Ctrl+C**; on Windows it sends 4 packets.

```
$ ping 192.168.1.1
PING 192.168.1.1 (192.168.1.1) 56(84) bytes of data.
64 bytes from 192.168.1.1: icmp_seq=1 ttl=64 time=1.21 ms
64 bytes from 192.168.1.1: icmp_seq=2 ttl=64 time=0.98 ms
64 bytes from 192.168.1.1: icmp_seq=3 ttl=64 time=1.05 ms
^C
--- 192.168.1.1 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2003ms
rtt min/avg/max/mdev = 0.980/1.080/1.210/0.097 ms
```

| Field | Meaning |
|---|---|
| `56(84) bytes` | 56 bytes ICMP data; 84 = 56 + 8 (ICMP header) + 20 (IP header) |
| `64 bytes from` | Size of the reply (56 data + 8 ICMP header) |
| `icmp_seq` | Sequence number; gaps mean lost packets |
| `ttl=64` | Time To Live left in the reply. Starts at 64 (Linux) / 128 (Windows) / 255, reduced by 1 at every router, so it hints at hop count and OS |
| `time` | Round-trip time (RTT) in ms |
| `packet loss` | % of requests with no reply |
| `rtt min/avg/max/mdev` | RTT statistics; `mdev` is the variation (jitter) |

Possible failures:
- `Destination Host Unreachable`: no ARP reply on the LAN, or a router has no route.
- `Request timed out` / 100% loss: host is down or a firewall blocks ICMP.
- `ping: unknown host`: DNS could not resolve the name.

Also try `ping 127.0.0.1` (tests the local TCP/IP stack only) and `ping google.com` (tests DNS and internet access).
