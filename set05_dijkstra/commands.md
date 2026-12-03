# Set 5 - Dijkstra's Shortest Path Algorithm

## Question
> a) Write a program to implement Dijkstra's Algorithm and find the shortest paths from a given source vertex.
> b) Execute and explain the output of any two or more of: `ping <destination IP>`, `netstat -rn` (or `ip route`), `arp -a` (or `ip neigh`)

## Part (a): Program

Files: `dijkstra.py`

**Hardcoded graph** (6 nodes, undirected; 0 = no link):

```
Edges: A-B 7, A-C 9, A-F 14, B-C 10, B-D 15, C-D 11, C-F 2, D-E 6, E-F 9
Source = A
```

**Algorithm:** set dist[source] = 0 and every other dist to ∞. Repeat: pick the unvisited node with the smallest dist and mark it visited, then for each neighbour v, if `dist[u] + w(u,v) < dist[v]`, update `dist[v]` and record `prev[v] = u`. Paths are rebuilt by following `prev[]` back to the source.

Complexity: O(V²) with the array approach used here; O((V+E) log V) with a min-heap. It needs **non-negative** edge weights. It is the algorithm behind link-state routing (OSPF).

### How to run

```
python3 dijkstra.py
```

### Output
```
Adjacency matrix:
      A    B    C    D    E    F
  A   0    7    9    0    0   14
  B   7    0   10   15    0    0
  C   9   10    0   11    0    2
  D   0   15   11    0    6    0
  E   0    0    0    6    0    9
  F  14    0    2    0    9    0

Source vertex: A 

Step 1: pick A (dist 0)
        update B = 7 via A
        update C = 9 via A
        update F = 14 via A
Step 2: pick B (dist 7)
        update D = 22 via B
Step 3: pick C (dist 9)
        update D = 20 via C
        update F = 11 via C
Step 4: pick F (dist 11)
        update E = 20 via F
Step 5: pick D (dist 20)
Step 6: pick E (dist 20)

Shortest paths from A
Node   Cost     Path
A      0        A
B      7        A -> B
C      9        A -> C
D      20       A -> C -> D
E      20       A -> C -> F -> E
F      11       A -> C -> F
```

---

## Part (b): Commands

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

### `ip neigh` (modern replacement for `arp -a`)
```
$ ip neigh
192.168.1.1 dev eth0 lladdr 3c:84:6a:12:9f:20 REACHABLE
192.168.1.15 dev eth0 lladdr 08:00:27:aa:bb:cc STALE
192.168.1.20 dev eth0  FAILED
```

| State | Meaning |
|---|---|
| `REACHABLE` | Mapping confirmed recently |
| `STALE` | Mapping is old; will be re-checked on next use |
| `DELAY` / `PROBE` | Being verified |
| `FAILED` | ARP request got no reply (host is down or doesn't exist) |
| `lladdr` | Link-layer (MAC) address |
