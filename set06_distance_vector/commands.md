# Set 6 - Distance Vector Routing

## Question
> a) Write a program to implement the Distance Vector Routing Algorithm and display the routing tables after convergence.
> b) Execute and explain the output of any two or more of: `netstat -rn` (or `ip route`), `ping <destination IP>`, `ifconfig` (or `ip addr`)

## Part (a): Program

Files: `distance_vector.py`

**Hardcoded network** (5 routers; 999 = INF = no direct link):

```
      A    B    C    D    E
A [   0,   2, INF,   1, INF ]
B [   2,   0,   3,   2, INF ]
C [ INF,   3,   0,   3,   1 ]
D [   1,   2,   3,   0,   1 ]
E [ INF, INF,   1,   1,   0 ]
```

**Algorithm (Bellman-Ford):** each router starts with only its direct link costs. In each round, every router receives its neighbours' distance vectors and updates
`D(x,y) = min over neighbours v { c(x,v) + D(v,y) }`, recording v as the next hop. The algorithm has **converged** when a round changes nothing. RIP works this way.

### How to run

```
python3 distance_vector.py
```

### Output
```
========================================
INITIAL TABLES (only direct links known)
========================================
Routing table of router A
  Dest   Cost   Next hop
  A      0      A
  B      2      B
  C      INF    -
  D      1      D
  E      INF    -

Routing table of router B
  Dest   Cost   Next hop
  A      2      A
  B      0      B
  C      3      C
  D      2      D
  E      INF    -

Routing table of router C
  Dest   Cost   Next hop
  A      INF    -
  B      3      B
  C      0      C
  D      3      D
  E      1      E

Routing table of router D
  Dest   Cost   Next hop
  A      1      A
  B      2      B
  C      3      C
  D      0      D
  E      1      E

Routing table of router E
  Dest   Cost   Next hop
  A      INF    -
  B      INF    -
  C      1      C
  D      1      D
  E      0      E

Iter 1: A->C improved INF -> 5 via B
Iter 1: A->C improved 5 -> 4 via D
Iter 1: A->E improved INF -> 2 via D
Iter 1: B->E improved INF -> 4 via C
Iter 1: B->E improved 4 -> 3 via D
Iter 1: C->A improved INF -> 5 via B
Iter 1: C->A improved 5 -> 4 via D
Iter 1: C->D improved 3 -> 2 via E
Iter 1: D->C improved 3 -> 2 via E
Iter 1: E->B improved INF -> 4 via C
Iter 1: E->A improved INF -> 2 via D
Iter 1: E->B improved 4 -> 3 via D
Iter 2: A->C improved 4 -> 3 via D
Iter 2: C->A improved 4 -> 3 via E
Iter 3: no changes

Converged after 3 iterations

========================================
FINAL ROUTING TABLES (after convergence)
========================================
Routing table of router A
  Dest   Cost   Next hop
  A      0      A
  B      2      B
  C      3      D
  D      1      D
  E      2      D

Routing table of router B
  Dest   Cost   Next hop
  A      2      A
  B      0      B
  C      3      C
  D      2      D
  E      3      D

Routing table of router C
  Dest   Cost   Next hop
  A      3      E
  B      3      B
  C      0      C
  D      2      E
  E      1      E

Routing table of router D
  Dest   Cost   Next hop
  A      1      A
  B      2      B
  C      2      E
  D      0      D
  E      1      E

Routing table of router E
  Dest   Cost   Next hop
  A      2      D
  B      3      D
  C      1      C
  D      1      D
  E      0      E
```

---

## Part (b): Commands

### `netstat -rn`
Shows the kernel **IP routing table**. `-r` = routes, `-n` = numeric. (`route -n` gives the same; Windows: `route print`.)

```
$ netstat -rn
Kernel IP routing table
Destination     Gateway         Genmask         Flags   MSS Window  irtt Iface
0.0.0.0         192.168.1.1     0.0.0.0         UG        0 0          0 eth0
172.17.0.0      0.0.0.0         255.255.0.0     U         0 0          0 docker0
192.168.1.0     0.0.0.0         255.255.255.0   U         0 0          0 eth0
```

| Column | Meaning |
|---|---|
| `Destination` + `Genmask` | Network this route covers. `0.0.0.0/0.0.0.0` = **default route** (everything else) |
| `Gateway` | Next-hop router. `0.0.0.0` = directly connected, no router needed |
| `Flags` | `U` = route is up, `G` = uses a gateway, `H` = host route (single IP) |
| `Iface` | Interface used to send the packet |
| `MSS`, `Window`, `irtt` | Old TCP tuning fields, normally 0 |

How a packet is routed: the kernel picks the matching route with the **longest prefix** (most specific mask).
- To 192.168.1.15: matches `192.168.1.0/24`, so it is sent directly on eth0 (after ARP for its MAC).
- To 8.8.8.8: only the default route matches, so it is sent to gateway 192.168.1.1.

### `ip route` (modern replacement for `netstat -rn`)
```
$ ip route
default via 192.168.1.1 dev eth0 proto dhcp metric 100
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1 linkdown
192.168.1.0/24 dev eth0 proto kernel scope link src 192.168.1.10 metric 100
```

| Part | Meaning |
|---|---|
| `default via 192.168.1.1` | Default route: unknown destinations go to router 192.168.1.1 |
| `192.168.1.0/24 dev eth0` | Directly connected subnet, reachable without a router |
| `proto dhcp` / `proto kernel` | Learned from DHCP / added automatically when the IP was configured |
| `scope link` | Destination is on the local link |
| `src 192.168.1.10` | Source IP used for packets on this route |
| `metric 100` | Route cost; lower wins when two routes match equally |

`ip route get 8.8.8.8` shows the exact route chosen for one destination:
```
8.8.8.8 via 192.168.1.1 dev eth0 src 192.168.1.10 uid 1000
```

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
