# Set 2 - Byte / Character Stuffing and De-stuffing (socket programming)

## Question
> a) Write a socket-programming application to demonstrate Byte/Character Stuffing and De-stuffing.
> b) Execute and explain the output of any two or more of: `netstat -an` (or `ss -an`), `ifconfig` (or `ip addr`), `ping <destination IP>`

## Part (a): Program

Files: `client.py`, `server.py`

**Idea:** the frame starts and ends with a special **FLAG** byte (`F` here). If FLAG appears inside the data, the receiver would think the frame ended. So the **sender puts an ESC byte (`E`) before every FLAG or ESC in the data**. The **receiver, on seeing ESC, drops it and treats the next byte as plain data**.

Example: `AB F CD E GH F E I` → `AB EF CD EE GH EF EE I`, then framed as `F...F`.

### How to run

```
# Terminal 1
python3 server.py

# Terminal 2
python3 client.py
```
The client asks for the data; include F and E characters to see stuffing. To use two machines, pass the server IP: `python3 client.py 192.168.1.10`.

### Output (server terminal)
```
Server waiting on port 5002 ...
Connected to ('127.0.0.1', 51476)
Received frame       : FABEFCDEEGHEFEEIF
After removing flags : ABEFCDEEGHEFEEI
After de-stuffing    : ABFCDEGHFEI
```

### Output (client terminal)
```
Enter data (F = flag, E = escape): ABFCDEGHFEI
FLAG = F  ESC = E
Original data  : ABFCDEGHFEI
After stuffing : ABEFCDEEGHEFEEI
Frame sent     : FABEFCDEEGHEFEEIF
Server de-stuffed : ABFCDEGHFEI
Match with original: True
```

---

## Part (b): Commands

### `netstat -an`
Lists all sockets (connections and listening ports). `-a` = all (including listening), `-n` = show numbers (IP and port) instead of names.

```
$ netstat -an
Active Internet connections (servers and established)
Proto Recv-Q Send-Q Local Address           Foreign Address         State
tcp        0      0 0.0.0.0:5002            0.0.0.0:*               LISTEN
tcp        0      0 127.0.0.53:53           0.0.0.0:*               LISTEN
tcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN
tcp        0      0 127.0.0.1:5002          127.0.0.1:45822         ESTABLISHED
tcp        0      0 127.0.0.1:45822         127.0.0.1:5002          ESTABLISHED
tcp        0      0 192.168.1.10:51544      142.250.183.14:443      TIME_WAIT
udp        0      0 127.0.0.53:53           0.0.0.0:*
udp        0      0 0.0.0.0:68              0.0.0.0:*
Active UNIX domain sockets (servers and established)
...
```
(Run it while this set's server is running and you will see its port `5002`.)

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
tcp    LISTEN     0      5              0.0.0.0:5002          0.0.0.0:*
tcp    LISTEN     0      128            0.0.0.0:22            0.0.0.0:*
tcp    ESTAB      0      0            127.0.0.1:5002        127.0.0.1:45822
tcp    ESTAB      0      0            127.0.0.1:45822       127.0.0.1:5002
tcp    TIME-WAIT  0      0         192.168.1.10:51544  142.250.183.14:443
```

| Column | Meaning |
|---|---|
| `Netid` | Socket type: tcp, udp, u_str (Unix) |
| `State` | `LISTEN`, `ESTAB`, `TIME-WAIT`; UDP shows `UNCONN` (no connection) |
| `Recv-Q` / `Send-Q` | For LISTEN sockets: pending connections / backlog size (5 = `listen(5)` in our server) |
| `Local` / `Peer Address:Port` | Both ends of the socket |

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
