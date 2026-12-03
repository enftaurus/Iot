# Set 8 - Concurrent Echo Server (TCP, multi-threaded)

## Question
> a) Write a Concurrent Echo Server program using TCP sockets. Demonstrate simultaneous connections from at least two clients.
> b) Execute and explain the output of any two or more of: `netstat -an` (or `ss -tan`), `telnet <server IP> <port>`, `ifconfig` (or `ip addr`)

## Part (a): Program

Files: `client.py`, `demo.py`, `server.py`

**Concurrent server:** the main thread only calls `accept()`. For each new connection it starts a **new thread** (`handle_client`) that echoes for that client, so several clients are served **at the same time**. (A C version would use `fork()`, one child process per client.)

Each client sends 5 messages with a 1-second pause between them, so the clients' messages interleave at the server. That interleaving is the proof of concurrency.

### How to run

```
# Terminal 1
python3 server.py

# Terminal 2 and 3 (start them together)
python3 client.py Client1
python3 client.py Client2

# or start 3 clients with one command:
python3 demo.py
```
To use two machines, pass the server IP: `python3 client.py Client1 192.168.1.10`.

### Output (server terminal)
```
Concurrent TCP echo server listening on port 5008
[Thread-1 (handle_client)] connected to ('127.0.0.1', 53534)  (active clients: 1)
[Thread-1 (handle_client)] from ('127.0.0.1', 53534) : Client1 message 1
[Thread-2 (handle_client)] connected to ('127.0.0.1', 53536)  (active clients: 2)
[Thread-2 (handle_client)] from ('127.0.0.1', 53536) : Client3 message 1
[Thread-3 (handle_client)] connected to ('127.0.0.1', 53540)  (active clients: 3)
[Thread-3 (handle_client)] from ('127.0.0.1', 53540) : Client2 message 1
[Thread-1 (handle_client)] from ('127.0.0.1', 53534) : Client1 message 2
[Thread-2 (handle_client)] from ('127.0.0.1', 53536) : Client3 message 2
[Thread-3 (handle_client)] from ('127.0.0.1', 53540) : Client2 message 2
[Thread-2 (handle_client)] from ('127.0.0.1', 53536) : Client3 message 3
[Thread-1 (handle_client)] from ('127.0.0.1', 53534) : Client1 message 3
[Thread-3 (handle_client)] from ('127.0.0.1', 53540) : Client2 message 3
[Thread-2 (handle_client)] from ('127.0.0.1', 53536) : Client3 message 4
[Thread-1 (handle_client)] from ('127.0.0.1', 53534) : Client1 message 4
[Thread-3 (handle_client)] from ('127.0.0.1', 53540) : Client2 message 4
[Thread-1 (handle_client)] from ('127.0.0.1', 53534) : Client1 message 5[Thread-2 (handle_client)] from ('127.0.0.1', 53536) : Client3 message 5

[Thread-3 (handle_client)] from ('127.0.0.1', 53540) : Client2 message 5
[Thread-1 (handle_client)] connection closed with ('127.0.0.1', 53534)
[Thread-2 (handle_client)] connection closed with ('127.0.0.1', 53536)
[Thread-3 (handle_client)] connection closed with ('127.0.0.1', 53540)
```

### Output (client terminal)
```
Client1 connected to 127.0.0.1 5008
Echo: Client1 message 1
Client3 connected to 127.0.0.1 5008
Echo: Client3 message 1
Client2 connected to 127.0.0.1 5008
Echo: Client2 message 1
Echo: Client1 message 2
Echo: Client3 message 2
Echo: Client2 message 2
Echo: Client3 message 3
Echo: Client1 message 3
Echo: Client2 message 3
Echo: Client3 message 4
Echo: Client1 message 4
Echo: Client2 message 4
Echo: Client3 message 5
Echo: Client1 message 5
Echo: Client2 message 5
```

---

## Part (b): Commands

### `netstat -an` / `ss -tan` while the echo server is running
`-t` TCP only, `-a` all, `-n` numeric. Start `server.py`, then run the command in another terminal; then start a client and run it again.

Only the server running:
```
$ ss -tan | grep 5008
LISTEN   0   5          0.0.0.0:5008        0.0.0.0:*
```
While a client is connected:
```
$ ss -tan | grep 5008
LISTEN   0   5          0.0.0.0:5008        0.0.0.0:*
ESTAB    0   0        127.0.0.1:5008      127.0.0.1:45822
ESTAB    0   0        127.0.0.1:45822     127.0.0.1:5008
```
Just after the client exits:
```
$ ss -tan | grep 5008
LISTEN     0   5        0.0.0.0:5008        0.0.0.0:*
TIME-WAIT  0   0      127.0.0.1:45822     127.0.0.1:5008
```
The same with netstat:
```
$ netstat -an | grep 5008
tcp   0   0 0.0.0.0:5008        0.0.0.0:*           LISTEN
tcp   0   0 127.0.0.1:5008      127.0.0.1:45822     ESTABLISHED
tcp   0   0 127.0.0.1:45822     127.0.0.1:5008      ESTABLISHED
```

| What you see | Explanation |
|---|---|
| `LISTEN 0.0.0.0:5008` | Server socket after `bind()` + `listen()`; accepts on all interfaces |
| `Send-Q 5` on the LISTEN line | Backlog from `listen(5)` |
| Two `ESTAB` lines | One TCP connection has two sockets: server side (port 5008) and client side (ephemeral port such as 45822, chosen by the OS) |
| `TIME-WAIT` | The client closed first, so its side waits 2×MSL before the port is freed |
| `Recv-Q`/`Send-Q` | 0 means no data stuck in buffers |

Other TCP states: `SYN-SENT`, `SYN-RECV` (handshake), `FIN-WAIT-1/2`, `CLOSE-WAIT`, `LAST-ACK` (closing).

For the concurrent server, start 2–3 clients (`python3 demo.py`) and run it while they are running: you see **one LISTEN socket and one ESTAB pair per client**, all on server port 5008. That proves several connections are being served at the same time. With the iterative server (Set 7), a second client would connect (kernel completes the handshake) but would not be served until the first finishes.
```
$ ss -tan | grep 5008
LISTEN  0  5        0.0.0.0:5008        0.0.0.0:*
ESTAB   0  0      127.0.0.1:5008      127.0.0.1:47062
ESTAB   0  0      127.0.0.1:5008      127.0.0.1:47066
ESTAB   0  0      127.0.0.1:5008      127.0.0.1:47072
ESTAB   0  0      127.0.0.1:47062     127.0.0.1:5008
ESTAB   0  0      127.0.0.1:47066     127.0.0.1:5008
ESTAB   0  0      127.0.0.1:47072     127.0.0.1:5008
```

### `telnet <server IP> <port>`
Opens a raw TCP connection to any port. It makes a handy **manual client** for testing our echo server: whatever you type is sent, and the server echoes it back.

Start `server.py`, then:
```
$ telnet 127.0.0.1 5008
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

Notes: telnet sends text **unencrypted** (port 23 was used for remote login; SSH replaced it). The line may arrive with `\r\n` at the end because telnet sends CR+LF. Telnet uses TCP only, so it cannot test the UDP servers; use `nc -u <ip> <port>` for those. If telnet is not installed: `sudo apt install telnet`, or use `nc <ip> 5008`.

**Concurrency check:** open two terminals and run `telnet 127.0.0.1 5008` in both. Type in either one: both get echoes immediately, and the server shows two different threads (`Thread-1`, `Thread-2`). With the iterative server in Set 7, the second telnet connects but gets no echo until the first one quits.

### `ifconfig`
Shows every network interface on the machine with its IP address, mask, MAC address and traffic counters. (Old net-tools command; on Windows use `ipconfig /all`.)

```
$ ifconfig
eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.10  netmask 255.255.255.0  broadcast 192.168.1.255
        inet6 fe80::a00:27ff:fe4e:66a1  prefixlen 64  scopeid 0x20<link>
        ether 08:00:27:4e:66:a1  txqueuelen 1000  (Ethernet)
        RX packets 15234  bytes 12873456 (12.8 MB)
        RX errors 0  dropped 0  overruns 0  frame 0
        TX packets 9876  bytes 1234567 (1.2 MB)
        TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0

lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
        inet6 ::1  prefixlen 128  scopeid 0x10<host>
        loop  txqueuelen 1000  (Local Loopback)
```

| Field | Meaning |
|---|---|
| `eth0`, `wlan0`, `lo` | Interface name: wired Ethernet, Wi-Fi, loopback |
| `flags=UP,RUNNING` | Interface is enabled and has a link |
| `mtu 1500` | Maximum Transmission Unit: largest frame payload (1500 bytes for Ethernet) |
| `inet` | IPv4 address of this host |
| `netmask 255.255.255.0` | Subnet mask (/24): first 24 bits are the network part |
| `broadcast` | Broadcast address of the subnet |
| `inet6 fe80::...` | IPv6 link-local address |
| `ether` | 48-bit MAC (hardware) address, used at the data link layer |
| `RX` / `TX packets` | Packets received / transmitted; `errors`, `dropped`, `collisions` show link problems |
| `lo 127.0.0.1` | Loopback: traffic to itself, never leaves the machine |

### `ip addr` (modern replacement for `ifconfig`)
```
$ ip addr
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00
    inet 127.0.0.1/8 scope host lo
    inet6 ::1/128 scope host
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    link/ether 08:00:27:4e:66:a1 brd ff:ff:ff:ff:ff:ff
    inet 192.168.1.10/24 brd 192.168.1.255 scope global dynamic eth0
       valid_lft 85912sec preferred_lft 85912sec
    inet6 fe80::a00:27ff:fe4e:66a1/64 scope link
```

| Field | Meaning |
|---|---|
| `state UP` | Link is up |
| `link/ether` | MAC address; `brd ff:ff:ff:ff:ff:ff` is the Ethernet broadcast MAC |
| `inet 192.168.1.10/24` | IPv4 address in CIDR form (/24 = 255.255.255.0) |
| `scope global` / `scope link` / `scope host` | Reachable from anywhere / only on local link / only this host |
| `dynamic`, `valid_lft` | Address came from DHCP; lease time remaining |
| `qdisc` | Queueing discipline used for outgoing packets |
