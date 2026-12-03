# Set 4 - Sliding Window Protocol (Go-Back-N)

## Question
> a) Write a program to implement the Sliding Window Protocol and demonstrate frame transmission, acknowledgements and retransmission.
> b) Execute and explain the output of any two or more of: `netstat -an` (or `ss -an`), `ping -c 4 <destination IP>`, `ifconfig` (or `ip addr`)

## Part (a): Program

Files: `sliding_window.py`

**Go-Back-N ARQ** with hardcoded values: 10 frames, window size 4, frame 5 lost once, ACK 6 lost once.

- The sender may have up to **4 unacknowledged frames** outstanding.
- The receiver accepts frames **only in order** and sends a **cumulative ACK** (ACK n means all frames ≤ n were received).
- **Lost frame (5):** the receiver discards 6 and 7 (out of order), the sender times out and **goes back** to retransmit 5, 6, 7, 8.
- **Lost ACK (6):** no retransmission is needed, because ACK 7 is cumulative and confirms 6 as well.

Edit `TOTAL_FRAMES`, `WINDOW_SIZE`, `LOST_FRAMES` and `LOST_ACKS` at the top to try other cases.

### How to run

```
python3 sliding_window.py
```

### Output
```
Total frames = 10  Window size = 4
Frames to lose: {5}  ACKs to lose: {6}

--- Round 1 : window [0 .. 3] ---
Sender   : sent frame 0
Sender   : sent frame 1
Sender   : sent frame 2
Sender   : sent frame 3
Receiver : frame 0 received, sending ACK 0
Sender   : got ACK 0 (cumulative - frames <= 0 confirmed)
Receiver : frame 1 received, sending ACK 1
Sender   : got ACK 1 (cumulative - frames <= 1 confirmed)
Receiver : frame 2 received, sending ACK 2
Sender   : got ACK 2 (cumulative - frames <= 2 confirmed)
Receiver : frame 3 received, sending ACK 3
Sender   : got ACK 3 (cumulative - frames <= 3 confirmed)
Sender   : window slides to 4

--- Round 2 : window [4 .. 7] ---
Sender   : sent frame 4
Sender   : sent frame 5
Sender   : sent frame 6
Sender   : sent frame 7
Receiver : frame 4 received, sending ACK 4
Sender   : got ACK 4 (cumulative - frames <= 4 confirmed)
Channel  : frame 5 LOST
Receiver : frame 6 out of order (expected 5) -> discarded
Receiver : frame 7 out of order (expected 5) -> discarded
Sender   : TIMEOUT for frame 5 -> Go-Back-N, retransmit from frame 5

--- Round 3 : window [5 .. 8] ---
Sender   : sent frame 5
Sender   : sent frame 6
Sender   : sent frame 7
Sender   : sent frame 8
Receiver : frame 5 received, sending ACK 5
Sender   : got ACK 5 (cumulative - frames <= 5 confirmed)
Receiver : frame 6 received, sending ACK 6
Channel  : ACK 6 LOST
Receiver : frame 7 received, sending ACK 7
Sender   : got ACK 7 (cumulative - frames <= 7 confirmed)
Receiver : frame 8 received, sending ACK 8
Sender   : got ACK 8 (cumulative - frames <= 8 confirmed)
Sender   : window slides to 9

--- Round 4 : window [9 .. 9] ---
Sender   : sent frame 9
Receiver : frame 9 received, sending ACK 9
Sender   : got ACK 9 (cumulative - frames <= 9 confirmed)
Sender   : window slides to 10

All 10 frames delivered.
Frames transmitted (incl. retransmissions): 13
```

---

## Part (b): Commands

### `netstat -an`
Lists all sockets (connections and listening ports). `-a` = all (including listening), `-n` = show numbers (IP and port) instead of names.

```
$ netstat -an
Active Internet connections (servers and established)
Proto Recv-Q Send-Q Local Address           Foreign Address         State
tcp        0      0 0.0.0.0:8000            0.0.0.0:*               LISTEN
tcp        0      0 127.0.0.53:53           0.0.0.0:*               LISTEN
tcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN
tcp        0      0 127.0.0.1:8000          127.0.0.1:45822         ESTABLISHED
tcp        0      0 127.0.0.1:45822         127.0.0.1:8000          ESTABLISHED
tcp        0      0 192.168.1.10:51544      142.250.183.14:443      TIME_WAIT
udp        0      0 127.0.0.53:53           0.0.0.0:*
udp        0      0 0.0.0.0:68              0.0.0.0:*
Active UNIX domain sockets (servers and established)
...
```
(To see a listening socket of your own, start a test server in another terminal with `python3 -m http.server 8000`, then run this command. The `8000` lines are that server.)

| Column | Meaning |
|---|---|
| `Proto` | tcp / udp (tcp6/udp6 for IPv6) |
| `Recv-Q` / `Send-Q` | Bytes waiting to be read by the app / not yet acknowledged by the peer |
| `Local Address` | This machine's IP:port. `0.0.0.0` = all interfaces |
| `Foreign Address` | Remote IP:port. `0.0.0.0:*` = no peer yet (listening) |
| `State` | TCP state (UDP has none: it is connectionless) |

TCP states you'll see:
| State | Meaning |
|---|---|
| `LISTEN` | Server waiting for connections (after `listen()`) |
| `SYN_SENT` / `SYN_RECV` | 3-way handshake in progress |
| `ESTABLISHED` | Connection open, data can flow |
| `FIN_WAIT1/2`, `CLOSE_WAIT`, `LAST_ACK` | Connection being closed |
| `TIME_WAIT` | Side that closed first waits 2×MSL so stray packets die out |

Well-known ports: 22 SSH, 53 DNS, 68 DHCP client, 80 HTTP, 443 HTTPS.

### `ss -an` (modern replacement for `netstat`)
Same information as `netstat -an`, faster. `-t` = TCP only, `-u` = UDP only, `-l` = listening only, `-p` = show process.

```
$ ss -an
Netid  State      Recv-Q Send-Q   Local Address:Port     Peer Address:Port
udp    UNCONN     0      0        127.0.0.53%lo:53            0.0.0.0:*
udp    UNCONN     0      0              0.0.0.0:68            0.0.0.0:*
tcp    LISTEN     0      5              0.0.0.0:8000          0.0.0.0:*
tcp    LISTEN     0      128            0.0.0.0:22            0.0.0.0:*
tcp    ESTAB      0      0            127.0.0.1:8000        127.0.0.1:45822
tcp    ESTAB      0      0            127.0.0.1:45822       127.0.0.1:8000
tcp    TIME-WAIT  0      0         192.168.1.10:51544  142.250.183.14:443
```

| Column | Meaning |
|---|---|
| `Netid` | Socket type: tcp, udp, u_str (Unix) |
| `State` | `LISTEN`, `ESTAB`, `TIME-WAIT`; UDP shows `UNCONN` (no connection) |
| `Recv-Q` / `Send-Q` | For LISTEN sockets: pending connections / backlog size (5 = `listen(5)` in our server) |
| `Local` / `Peer Address:Port` | Both ends of the socket |

### `ping -c 4 <destination IP>`
`-c 4` = send exactly **4** ICMP Echo Requests and stop (no Ctrl+C needed). Windows does this by default; there the flag is `-n 4`.

```
$ ping -c 4 8.8.8.8
PING 8.8.8.8 (8.8.8.8) 56(84) bytes of data.
64 bytes from 8.8.8.8: icmp_seq=1 ttl=117 time=14.2 ms
64 bytes from 8.8.8.8: icmp_seq=2 ttl=117 time=13.8 ms
64 bytes from 8.8.8.8: icmp_seq=3 ttl=117 time=14.0 ms
64 bytes from 8.8.8.8: icmp_seq=4 ttl=117 time=15.1 ms

--- 8.8.8.8 ping statistics ---
4 packets transmitted, 4 received, 0% packet loss, time 3005ms
rtt min/avg/max/mdev = 13.800/14.275/15.100/0.497 ms
```

| Field | Meaning |
|---|---|
| `56(84) bytes` | 56 bytes ICMP data; 84 = 56 + 8 ICMP header + 20 IP header |
| `icmp_seq=1..4` | Sequence number of each request |
| `ttl=117` | Remaining TTL. Google's server likely started at 128, so the reply crossed about 11 routers |
| `time` | Round-trip time; tens of ms for an internet host vs ~1 ms on the LAN |
| `4 transmitted, 4 received, 0% loss` | All replies came back |
| `time 3005ms` | Total duration (~1 s gap between requests) |
| `rtt min/avg/max/mdev` | RTT statistics; `mdev` = jitter |

Other useful flags: `-i 0.5` (interval), `-s 1000` (packet size), `-t 5` (set TTL).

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
