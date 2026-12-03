# Set 9 - Iterative Echo Server and Client (UDP)

## Question
> a) Write an Iterative Echo Server and Client program using UDP sockets.
> b) Execute and explain the output of any two or more of: `netstat -anu` (or `ss -uan`), `ping <server IP>`, `arp -a`

## Part (a): Program

Files: `client.py`, `server.py`

**UDP is connectionless:** no `listen()`, `accept()` or `connect()` is needed.
Server: `socket(SOCK_DGRAM) → bind() → loop { recvfrom() → sendto(same data, sender addr) }`. It handles one datagram at a time (iterative).
Client: `socket(SOCK_DGRAM) → sendto() → recvfrom()`. It sets a **timeout**, because UDP gives no delivery guarantee and a lost datagram would otherwise block forever.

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
Iterative UDP echo server listening on port 5009
Received from ('127.0.0.1', 35282) : Hello
Received from ('127.0.0.1', 35282) : Computer Networks
Received from ('127.0.0.1', 35282) : UDP echo test
Received from ('127.0.0.1', 35282) : bye
```

### Output (client terminal)
```
Sent: Hello | Echo: Hello
Sent: Computer Networks | Echo: Computer Networks
Sent: UDP echo test | Echo: UDP echo test
Sent: bye | Echo: bye
```

---

## Part (b): Commands

### `netstat -anu` / `ss -uan` while the UDP server is running
`-u` = UDP sockets only, `-a` all, `-n` numeric.

```
$ netstat -anu
Active Internet connections (servers and established)
Proto Recv-Q Send-Q Local Address           Foreign Address         State
udp        0      0 0.0.0.0:5009            0.0.0.0:*
udp        0      0 127.0.0.53:53           0.0.0.0:*
udp        0      0 0.0.0.0:68              0.0.0.0:*
udp        0      0 0.0.0.0:5353            0.0.0.0:*
```
```
$ ss -uan
State    Recv-Q  Send-Q   Local Address:Port    Peer Address:Port
UNCONN   0       0              0.0.0.0:5009         0.0.0.0:*
UNCONN   0       0        127.0.0.53%lo:53           0.0.0.0:*
UNCONN   0       0              0.0.0.0:68           0.0.0.0:*
UNCONN   0       0              0.0.0.0:5353         0.0.0.0:*
```

| What you see | Explanation |
|---|---|
| `0.0.0.0:5009` | Our UDP echo server, bound to all interfaces |
| `State` empty / `UNCONN` | UDP is **connectionless**: no LISTEN, no ESTABLISHED, no handshake. The server socket just receives datagrams from anyone |
| `Foreign Address 0.0.0.0:*` | Not tied to any peer; every `recvfrom()` returns the sender's address |
| No extra line per client | Unlike TCP, clients do not create new sockets on the server side; one socket serves all |
| `Recv-Q` | Datagrams waiting to be read; it grows if the server is slow |
| `:53` | DNS (systemd-resolved stub) |
| `:68` | DHCP client |
| `:5353` | mDNS (Avahi/Bonjour) |

The client socket appears only while the client runs, for example `udp 0 0 0.0.0.0:39802 0.0.0.0:*`, on an ephemeral port.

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

### `arp -a`
Shows the ARP cache: the IP-to-MAC mappings this host has learned on the local network. ARP (Address Resolution Protocol) finds the MAC address for an IP address on the same LAN by broadcasting "Who has 192.168.1.1?".

```
$ arp -a
_gateway (192.168.1.1) at 3c:84:6a:12:9f:20 [ether] on eth0
? (192.168.1.15) at 08:00:27:aa:bb:cc [ether] on eth0
```
Windows output looks like:
```
Interface: 192.168.1.10 --- 0x5
  Internet Address      Physical Address      Type
  192.168.1.1           3c-84-6a-12-9f-20     dynamic
  192.168.1.255         ff-ff-ff-ff-ff-ff     static
```

| Field | Meaning |
|---|---|
| `192.168.1.1` | IP address of a neighbour (here the default gateway/router) |
| `3c:84:6a:12:9f:20` | Its MAC address |
| `[ether]` | Hardware type Ethernet |
| `on eth0` | Interface it was learned on |
| `dynamic` / `static` | Learned by ARP and will expire / entered manually |
| `?` | No hostname found for that IP |

Tip: run `ping` to a new host on the LAN first, then `arp -a` again: a new entry appears because ARP had to resolve its MAC before the ping could be sent. Hosts outside the LAN never appear; only the gateway's MAC is needed for them.
