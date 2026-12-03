# Set 1 - Bit Stuffing and Bit De-stuffing (socket programming)

## Question
> a) Write a socket-programming application to demonstrate Bit Stuffing and Bit De-stuffing.
> b) Execute and explain the output of any two or more of: `ifconfig`, `arp -a`, `ping <destination IP>`

## Part (a): Program

Files: `client.py`, `server.py`

**Idea:** HDLC-style frames start and end with the flag `01111110`. If the data itself contains six 1s in a row, the receiver would mistake it for a flag. So the **sender inserts a `0` after every five consecutive `1`s** (bit stuffing), and the **receiver removes the `0` that follows five consecutive `1`s** (de-stuffing).

- Client (sender): asks you for the binary data, stuffs it, adds flags, sends over TCP.
- Server (receiver): removes flags, de-stuffs, prints the original and sends it back for verification.

### How to run

```
# Terminal 1
python3 server.py

# Terminal 2
python3 client.py
```
The client asks for the binary data. To use two machines, pass the server IP: `python3 client.py 192.168.1.10`.

### Output (server terminal)
```
Server waiting on port 5001 ...
Connected to ('127.0.0.1', 43150)
Received frame        : 01111110011111011011111010111110001111110
After removing flags  : 0111110110111110101111100
After de-stuffing     : 0111111101111110111110
```

### Output (client terminal)
```
Enter binary data: 0111111101111110111110
Original data   : 0111111101111110111110
After stuffing  : 0111110110111110101111100
Frame sent      : 01111110011111011011111010111110001111110
Bits added      : 3
Server de-stuffed: 0111111101111110111110
Match with original: True
```

---

## Part (b): Commands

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
