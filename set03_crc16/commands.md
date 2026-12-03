# Set 3 - 16-bit CRC Error Detection

## Question
> a) Write a program to implement 16-bit CRC Error Detection. Generate the CRC at the sender and verify the received data at the receiver.
> b) Execute and explain the output of any two or more of: `ping <destination IP>`, `netstat -s`, `arp -a` (or `ip neigh`)

## Part (a): Program

Files: `crc16.py`

**Generator:** CRC-16-CCITT, x¹⁶ + x¹² + x⁵ + 1 = `10001000000100001` (17 bits, so the CRC is 16 bits).

**Sender:** append 16 zeros to the data, divide by the generator using modulo-2 (XOR) division, and the 16-bit remainder is the CRC. Transmit `data + CRC`.
**Receiver:** divide the received frame by the same generator. Remainder all zeros means no error; any non-zero bit means an error was detected and the frame is discarded.

Case 2 flips one bit to show detection. The data is hardcoded in `DATA`; change it if the examiner gives you different data.

### How to run

```
python3 crc16.py
```

### Output
```
=== Case 1: No error ===
----- SENDER -----
Data             : 1101011011110010
Generator        : 10001000000100001
Data + 16 zeros  : 11010110111100100000000000000000
CRC (remainder)  : 0111000011011100   (hex 0x70DC)
Transmitted frame: 11010110111100100111000011011100
----- RECEIVER -----
Received frame   : 11010110111100100111000011011100
Remainder        : 0000000000000000
Result           : NO ERROR - data accepted = 1101011011110010

=== Case 2: Bit 3 flipped in channel ===
----- RECEIVER -----
Received frame   : 11000110111100100111000011011100
Remainder        : 0000001101110011
Result           : ERROR DETECTED - frame discarded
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

### `netstat -s`
Prints per-protocol **statistics** (counters since boot) for IP, ICMP, TCP and UDP. Useful for spotting errors, retransmissions and drops.

```
$ netstat -s
Ip:
    Forwarding: 2
    152340 total packets received
    0 forwarded
    0 incoming packets discarded
    151987 incoming packets delivered
    98765 requests sent out
Icmp:
    45 ICMP messages received
    0 input ICMP message failed
    ICMP input histogram:
        destination unreachable: 12
        echo replies: 33
    40 ICMP messages sent
    ICMP output histogram:
        destination unreachable: 7
        echo requests: 33
Tcp:
    1250 active connection openings
    15 passive connection openings
    8 failed connection attempts
    20 connection resets received
    6 connections established
    140012 segments received
    95120 segments sent out
    312 segments retransmitted
    0 bad segments received
    41 resets sent
Udp:
    11234 packets received
    5 packets to unknown port received
    0 packet receive errors
    11300 packets sent
```

| Counter | Meaning |
|---|---|
| `Ip: total packets received / delivered` | Packets reaching IP / handed up to TCP, UDP or ICMP |
| `Forwarding: 2` | Host is not acting as a router (1 = router) |
| `incoming packets discarded` | Dropped (bad header, no buffer) |
| `Icmp: echo requests / echo replies` | Counts from `ping`; sending 33 pings gives `echo requests: 33` out and `echo replies: 33` in |
| `destination unreachable` | ICMP errors received or sent |
| `active connection openings` | Connections this host started with `connect()` (sent SYN) |
| `passive connection openings` | Connections accepted by a listening server |
| `failed connection attempts` | Handshakes that failed (for example, RST to a closed port) |
| `segments retransmitted` | TCP resent lost segments; the ratio to `segments sent out` indicates loss or congestion |
| `resets sent/received` | RST segments that aborted connections |
| `Udp: packets to unknown port` | UDP datagrams for a port with no socket (answered with ICMP port unreachable) |
| `receive errors` | UDP drops, for example when the buffer is full |

Try it: note the ICMP counters, run `ping -c 5 <ip>`, run `netstat -s` again, and echo requests/replies go up by 5. Use `netstat -st` for TCP only and `netstat -su` for UDP only.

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
