# Set 10 - Viva Questions

The questions about this set's program come first, then the network commands, then the rest of the Computer Networks syllabus.

---

## 9. Transport Layer: TCP and UDP

**Q. Job of the transport layer?**
Process-to-process delivery, using port numbers. TCP also provides reliability, ordering, flow control and congestion control.

**Q. What is a port number?**
A 16-bit number (0–65535) that identifies a process. 0–1023 are well-known, 1024–49151 registered, and 49152–65535 dynamic/ephemeral (used by clients).

**Q. Well-known ports?**
FTP 20/21, SSH 22, Telnet 23, SMTP 25, DNS 53, DHCP 67/68, HTTP 80, POP3 110, IMAP 143, SNMP 161, HTTPS 443, RIP 520.

**Q. What is a socket?**
An endpoint of communication, made of IP address + port + protocol. A TCP connection is uniquely identified by the 4-tuple (src IP, src port, dst IP, dst port).

**Q. TCP vs UDP?**
| | TCP | UDP |
|---|---|---|
| Connection | Connection-oriented (3-way handshake) | Connectionless |
| Reliability | Reliable: ACKs, retransmission | Unreliable, best effort |
| Order | In order | No ordering |
| Flow and congestion control | Yes | No |
| Header | 20–60 bytes | 8 bytes |
| Data | Byte stream | Message (datagram) boundaries kept |
| Speed | Slower, more overhead | Faster |
| Uses | HTTP, FTP, SMTP, SSH | DNS, DHCP, video/voice streaming, online games, SNMP |

**Q. TCP 3-way handshake?**
1. Client → SYN (seq = x)
2. Server → SYN + ACK (seq = y, ack = x+1)
3. Client → ACK (ack = y+1)

The connection is then ESTABLISHED.

**Q. Why 3-way and not 2-way?**
Both sides need to agree on initial sequence numbers and confirm that the other side is receiving. It also prevents old duplicate SYNs from opening connections.

**Q. TCP connection termination?**
A 4-way exchange: FIN → ACK → FIN → ACK. The side that closes first goes into TIME_WAIT for 2×MSL.

**Q. Why TIME_WAIT?**
So a lost final ACK can be resent, and so old delayed segments die out before the same port pair is reused.

**Q. TCP header fields?**
Source port, Destination port, Sequence number, Acknowledgement number, Header length, Flags (URG, ACK, PSH, RST, SYN, FIN), Window size, Checksum, Urgent pointer, Options.

**Q. UDP header fields?**
Source port, Destination port, Length, Checksum: 8 bytes in total.

**Q. TCP congestion control?**
Slow start (cwnd doubles each RTT up to ssthresh), then congestion avoidance (+1 MSS per RTT). On a timeout: ssthresh = cwnd/2 and cwnd = 1. On 3 duplicate ACKs: fast retransmit and fast recovery.

**Q. Flow control vs congestion control?**
Flow control protects the **receiver** (rwnd). Congestion control protects the **network** (cwnd).

**Q. Socket calls for a TCP server and client?**
Server: `socket() → bind() → listen() → accept() → recv()/send() → close()`.
Client: `socket() → connect() → send()/recv() → close()`.

**Q. Socket calls for UDP?**
Server: `socket(SOCK_DGRAM) → bind() → recvfrom()/sendto()`.
Client: `socket(SOCK_DGRAM) → sendto()/recvfrom()`. There is no listen, accept or connect.

**Q. AF_INET, SOCK_STREAM and SOCK_DGRAM?**
`AF_INET` = IPv4 address family (`AF_INET6` for IPv6). `SOCK_STREAM` = TCP. `SOCK_DGRAM` = UDP.

**Q. What does bind() do?**
It attaches the socket to a local IP and port. `0.0.0.0` means all interfaces.

**Q. What does listen(5) mean?**
It marks the socket as passive (a server). 5 is the backlog: the maximum number of pending connections waiting for accept().

**Q. What does accept() return?**
A **new** socket for that particular client plus the client's address. The original socket keeps listening.

**Q. Why doesn't the client call bind()?**
The OS automatically assigns it an ephemeral port when it calls connect() or sendto().

**Q. What does recv() returning empty data mean?**
The peer closed the connection (it sent FIN).

**Q. Why do you use SO_REUSEADDR?**
So the server can restart immediately on the same port even while old connections are still in TIME_WAIT. Without it you get "Address already in use".

**Q. Iterative vs concurrent server?**
An iterative server handles one client at a time, so others wait. It is simple, and suits short requests. A concurrent server handles many clients at once using a thread or process per client (or select/poll). It suits long sessions.

**Q. How did you make the TCP server concurrent?**
The main thread loops on `accept()`. For each client it starts a new `threading.Thread` running `handle_client(conn, addr)`, and the main thread goes straight back to accept.

**Q. Other ways to build a concurrent server?**
`fork()` a child process per client (classic in C), a thread pool, or I/O multiplexing with `select()`/`poll()`/`epoll()` (single-threaded, event-driven), or asyncio.

**Q. fork() vs thread?**
fork() creates a separate process with its own memory: heavier, but isolated. Threads share memory: lighter and faster to create, but shared data needs locks.

**Q. How did you show concurrency?**
I opened two client terminals and typed messages in both. Each got its echo immediately, and the server log showed two different threads (Thread-1, Thread-2) serving them at the same time. `ss -tan` shows several ESTABLISHED connections on the same server port.

**Q. Why is a UDP server naturally iterative?**
It has only one socket and no connections. It just loops on recvfrom/sendto, and each datagram is independent.

**Q. How is the UDP server concurrent?**
The main loop only calls `recvfrom()` and starts a thread for each datagram. That thread does the processing (a 2-second sleep) and calls `sendto()`. If two clients send at about the same time, both replies come back after ~2 s instead of the second waiting ~4 s.

**Q. Do UDP clients get separate sockets on the server?**
No. One server socket receives from everyone. `recvfrom()` returns the sender's address, and we reply to that address.

**Q. Why does the UDP client use a timeout?**
UDP has no reliability. If a request or reply is lost, `recvfrom()` would block forever.

**Q. Can two clients connect to the same server port at once?**
Yes. Each connection is unique by its 4-tuple, and the clients have different source ports.

**Q. What happens if the client runs before the server?**
TCP gives "Connection refused" (the host answers with RST). With UDP, sendto succeeds but no reply comes, so the client times out (the server host may send ICMP port unreachable).

**Q. What is an echo server?**
A server that sends back exactly what it receives. It is used to test connectivity; the standard echo service is port 7.

**Q. What is 127.0.0.1?**
The loopback address: traffic stays inside the same machine. It lets you test client and server on one computer.

---

---

## 10. Application Layer

**Q. What is DNS?**
Domain Name System, which translates names to IP addresses. It is hierarchical: root servers, then TLD servers (.com), then authoritative servers (google.com). It uses UDP port 53, and TCP for large replies and zone transfers.

**Q. Recursive vs iterative DNS query?**
In a recursive query the resolver does all the work and returns the final answer. In an iterative query each server returns a referral to the next server, and the client asks that one.

**Q. DNS record types?**
A (IPv4), AAAA (IPv6), CNAME (alias), MX (mail server), NS (name server), PTR (reverse lookup), SOA (zone authority), TXT.

**Q. nslookup vs dig?**
Both query DNS. nslookup gives simple output. dig shows the full detail: header, flags, question and answer sections, TTL, and query time.

**Q. What does "non-authoritative answer" mean?**
The answer came from a resolver's cache, not from the domain's own name server.

**Q. What is HTTP?**
HyperText Transfer Protocol, a request/response protocol that runs over TCP 80 (HTTPS uses 443 with TLS). It is stateless. Methods: GET, POST, PUT, DELETE, HEAD. Status codes: 200 OK, 301 Moved, 404 Not Found, 500 Server Error.

**Q. Persistent vs non-persistent HTTP?**
Non-persistent HTTP opens a new TCP connection per object. Persistent HTTP (HTTP/1.1 keep-alive) reuses one connection for many objects.

**Q. What are cookies?**
Small pieces of data stored by the browser. They let a stateless HTTP server remember state such as sessions and logins.

**Q. FTP?**
File Transfer Protocol. It uses two TCP connections: port 21 for control and port 20 for data (active mode).

**Q. Email protocols?**
SMTP (25) sends and pushes mail. POP3 (110) downloads mail and usually deletes it from the server. IMAP (143) keeps mail on the server and syncs folders.

**Q. Telnet vs SSH?**
Both provide remote login. Telnet (port 23) sends everything in **plain text**, including passwords. SSH (port 22) is **encrypted**. We used telnet only as a raw TCP client to test our echo server.

**Q. SNMP?**
Simple Network Management Protocol, used for monitoring devices. It runs over UDP 161/162.

---

---

## 12. Network Commands

**Q. ifconfig vs ip addr?**
Both show interfaces, IP addresses and MAC addresses. `ifconfig` comes from the old net-tools package; `ip addr` comes from iproute2 and is the modern replacement. Windows uses `ipconfig`.

**Q. What is the `lo` interface?**
The loopback interface, 127.0.0.1. Traffic sent to it never leaves the machine.

**Q. What is MTU? Typical value?**
Maximum Transmission Unit: the largest packet a link can carry without fragmentation. It is 1500 bytes for Ethernet and 65536 for loopback.

**Q. Ping output: what do 56(84) bytes, ttl and time mean?**
56 bytes of ICMP data; 84 = 56 + 8 ICMP header + 20 IP header. `ttl` is how many hops the reply has left: it starts at 64 on Linux and 128 on Windows, so it hints at the number of routers crossed. `time` is the round-trip time.

**Q. What does ping -c 4 do?**
It sends exactly 4 packets and stops (Linux). On Windows the equivalent is `-n 4`.

**Q. Ping says "Destination Host Unreachable". Why?**
There was no ARP reply on the local network, or a router has no route. A "Request timed out" result usually means a firewall or a host that is down.

**Q. Ping succeeds by IP but fails by name. What's wrong?**
DNS resolution is failing.

**Q. arp -a: when does a new entry appear?**
After communicating with a new host on the same LAN, for example after pinging it. Hosts beyond the router never appear, only the gateway's MAC.

**Q. ip neigh states?**
REACHABLE (recently confirmed), STALE (old), DELAY/PROBE (being checked), FAILED (no reply).

**Q. netstat -an: what do -a and -n mean?**
`-a` shows all sockets, including listening ones. `-n` shows numeric addresses and ports instead of names. Add `-t` for TCP, `-u` for UDP, `-p` for the owning process.

**Q. What do LISTEN, ESTABLISHED and TIME_WAIT mean in netstat?**
LISTEN: a server is waiting for connections. ESTABLISHED: a connection is open. TIME_WAIT: the connection is closed and the socket is waiting 2×MSL before being released.

**Q. Why does a UDP socket show no state?**
UDP is connectionless, so there is no LISTEN or ESTABLISHED. `ss` shows it as `UNCONN`.

**Q. One TCP connection shows two ESTABLISHED lines on localhost. Why?**
Both ends are on the same machine: one line is the server socket and one is the client socket.

**Q. What is 0.0.0.0 in Local Address?**
The socket is bound to all interfaces.

**Q. netstat vs ss?**
They give the same information. `ss` (iproute2) is newer and faster because it reads data directly from the kernel.

**Q. What does netstat -s show?**
Protocol statistics: packets received and sent, errors, ICMP message counts, TCP active and passive opens, retransmitted segments, and UDP packets sent to unknown ports.

**Q. netstat -rn / ip route: what is the default route?**
`0.0.0.0` / `default via <gateway>`: where packets go when no specific route matches. Flags: U = up, G = via gateway, H = host route.

**Q. What is the telnet command used for in the lab?**
To open a raw TCP connection to our server's port and type messages by hand, which acts as a manual echo client. "Connection refused" means nothing is listening on that port.

**Q. Can telnet test the UDP server?**
No, telnet uses TCP only. Use `nc -u <ip> <port>` instead.

**Q. nslookup/dig output: what is TTL in DNS?**
How many seconds the record may be cached before it must be looked up again. It is unrelated to the IP TTL.

**Q. Other useful commands?**
`traceroute`/`tracert` (path to a host), `hostname -I` (own IP), `route -n`, `nc` (netcat), `tcpdump` and Wireshark (packet capture), `curl` (HTTP), `whois`.

---

---

## 1. Basics and Network Models

**Q. What is a computer network?**
A set of devices (nodes) connected by links that share data and resources.

**Q. Types of networks by area?**
PAN (a few metres, Bluetooth), LAN (building), MAN (city), WAN (country or world; the Internet is the largest).

**Q. Network topologies?**
Bus, star, ring, mesh, tree and hybrid. Star is the most common in LANs (all devices connect to a switch). Mesh is the most reliable; a full mesh needs n(n-1)/2 links.

**Q. What is a protocol? Name its elements.**
A set of rules for communication. Its elements are **syntax** (format), **semantics** (meaning) and **timing** (when and how fast).

**Q. The 7 OSI layers, from bottom to top?**
Physical, Data Link, Network, Transport, Session, Presentation, Application.
Mnemonic: "**P**lease **D**o **N**ot **T**hrow **S**ausage **P**izza **A**way".

**Q. Function of each OSI layer and its data unit?**
| Layer | Job | PDU | Devices / protocols |
|---|---|---|---|
| Physical | Send raw bits over the medium | Bits | Hub, repeater, cables |
| Data Link | Framing, MAC addressing, error and flow control on a link | Frame | Switch, bridge, Ethernet, PPP |
| Network | Logical (IP) addressing, routing | Packet | Router, IP, ICMP |
| Transport | Process-to-process delivery, reliability, ports | Segment (TCP) / Datagram (UDP) | TCP, UDP |
| Session | Set up and manage dialogs, sync points | Data | RPC |
| Presentation | Translation, encryption, compression | Data | SSL/TLS, JPEG |
| Application | Services to the user | Data / Message | HTTP, FTP, DNS, SMTP |

**Q. TCP/IP model layers?**
4 layers: Network Access (Link), Internet, Transport, Application. A 5-layer version splits Link into Physical and Data Link.

**Q. OSI vs TCP/IP?**
OSI is a 7-layer reference model, defined before its protocols. TCP/IP has 4 or 5 layers, its protocols came first, and it is what the Internet actually uses.

**Q. What is encapsulation?**
Each layer adds its own header (the data link layer also adds a trailer) to the data from the layer above. The receiver strips them in reverse order (decapsulation).

**Q. Types of addresses in TCP/IP?**
Physical/MAC (48-bit, data link layer), logical/IP (32-bit IPv4, network layer), port (16-bit, transport layer), and application-specific addresses (URL, email).

**Q. Simplex, half duplex and full duplex?**
Simplex: one direction only (keyboard). Half duplex: both directions, one at a time (walkie-talkie). Full duplex: both directions at once (phone call).

**Q. Bandwidth, throughput and latency?**
Bandwidth is the maximum data rate of the link. Throughput is the rate actually achieved. Latency is the delay, made up of propagation + transmission + queuing + processing delay.

**Q. Transmission delay vs propagation delay?**
Transmission delay = packet size / bandwidth (time to put the bits on the wire). Propagation delay = distance / signal speed (time for one bit to travel).

---

---

## 2. Physical Layer

**Q. Guided vs unguided media?**
Guided media are wired: twisted pair, coaxial cable, optical fibre. Unguided media are wireless: radio, microwave, infrared.

**Q. Why is fibre better than copper?**
Higher bandwidth, lower attenuation, immune to electromagnetic interference, and more secure.

**Q. Hub vs switch vs router?**
A hub works at layer 1 and repeats bits to all ports (one collision domain). A switch works at layer 2 and forwards frames by MAC address (each port is its own collision domain). A router works at layer 3 and forwards packets between networks by IP address (it separates broadcast domains).

**Q. Collision domain vs broadcast domain?**
A collision domain is where frames can collide; switches and routers break it up. A broadcast domain is where a broadcast reaches; only routers (or VLANs) break it up.

**Q. Nyquist and Shannon formulas?**
Nyquist (noiseless channel): C = 2B log₂L. Shannon (noisy channel): C = B log₂(1 + SNR).

**Q. Multiplexing types?**
FDM (frequency), TDM (time slots), WDM (wavelength, used in fibre), CDM (codes).

---

---

## 3. Data Link Layer: Framing

**Q. What is framing?**
Dividing the bit stream into frames, so the receiver knows where each frame starts and ends.

**Q. Framing methods?**
Character count, byte (character) stuffing with flag bytes, bit stuffing with flag bits, and physical-layer coding violations.

**Q. What is bit stuffing?**
In bit-oriented protocols (HDLC) the flag is `01111110`. To stop data from looking like a flag, the **sender inserts a 0 after every five consecutive 1s**, and the **receiver removes the 0 that follows five consecutive 1s**.

**Q. Why five 1s?**
The flag has six 1s in a row. Inserting a 0 after five guarantees the data never contains six consecutive 1s.

**Q. Bit-stuff `01111110`.**
`011111010`. A 0 is inserted after the fifth 1, so the result is one bit longer.

**Q. Does the receiver remove a 0 after five 1s even if it was original data?**
Yes. The sender also stuffed a 0 there, so after de-stuffing the original data is restored exactly.

**Q. What is byte/character stuffing?**
In byte-oriented protocols (PPP) a FLAG byte marks the frame boundaries. If FLAG or ESC appears in the data, the **sender inserts an ESC byte before it**. The **receiver drops each ESC and keeps the byte after it as data**.

**Q. Why must ESC itself be stuffed?**
Otherwise a real ESC in the data would make the receiver drop it and misread the next byte.

**Q. In the byte stuffing program, what are FLAG and ESC?**
`F` and `E`. The data `ABFCDEGHFEI` stuffs to `ABEFCDEEGHEFEEI`.

**Q. Which protocols use each method?**
HDLC uses bit stuffing. PPP uses byte stuffing, with flag 0x7E and escape 0x7D.

**Q. Disadvantage of byte stuffing?**
It is tied to 8-bit characters, and the overhead can be large if the data contains many FLAG/ESC bytes. Bit stuffing works for any number of bits.

**Q. Why did we use sockets for these programs?**
To simulate a real sender and receiver: the client is the sender's data link layer, the server is the receiver's, and the TCP connection plays the physical channel.

---

---

## 4. Error Detection and Correction

**Q. Types of errors?**
Single-bit errors (one bit changes) and burst errors (several consecutive bits change).

**Q. Error detection methods?**
Parity check (simple and 2D), checksum, and CRC.

**Q. What is CRC?**
Cyclic Redundancy Check. The data is treated as a polynomial and divided (modulo-2) by an agreed generator polynomial. The remainder, called the CRC, is appended. The receiver divides the whole frame by the same generator, and a zero remainder means no error was detected.

**Q. Steps at the sender?**
With a generator of degree r: append r zeros to the data, divide using XOR, and replace the zeros with the r-bit remainder.

**Q. Steps at the receiver?**
Divide the received codeword by the generator. A remainder of 0 means accept; anything else means an error, so the frame is discarded.

**Q. Which generator did you use?**
CRC-16-CCITT: x¹⁶ + x¹² + x⁵ + 1 = `10001000000100001` (17 bits), which gives a 16-bit CRC. CRC-16-IBM, x¹⁶ + x¹⁵ + x² + 1, is another standard choice.

**Q. Why is modulo-2 division just XOR?**
In modulo-2 arithmetic there is no carry or borrow, so addition and subtraction are both XOR.

**Q. Why does a generator of degree r give an r-bit CRC?**
The remainder is always one degree lower than the divisor, and the divisor has r+1 bits.

**Q. What errors does CRC-16 detect?**
All single-bit and double-bit errors, all odd numbers of errors (when the generator has the factor (x+1)), all burst errors of length ≤ 16, and 99.997% of longer bursts.

**Q. Can CRC correct errors?**
No, it only detects them. The receiver discards the frame and asks for retransmission (ARQ).

**Q. Where is CRC used?**
Ethernet (CRC-32 in the frame trailer, the FCS field), HDLC, USB, disks and ZIP files.

**Q. What is a checksum?**
The data is split into 16-bit words and added using one's complement, and the complement of the sum is sent. TCP, UDP and IP headers use it. It is weaker than CRC.

**Q. What is parity?**
One extra bit that makes the number of 1s even (or odd). It detects all single-bit errors, but not errors in an even number of bits.

**Q. What is Hamming distance?**
The number of bit positions in which two codewords differ. Detecting d errors needs a minimum distance of d+1; correcting d errors needs 2d+1.

**Q. What is a Hamming code?**
An error-correcting code that places parity bits at positions 1, 2, 4, 8, ... It can correct single-bit errors. You need 2^r ≥ m + r + 1 parity bits.

**Q. FEC vs ARQ?**
Forward Error Correction adds enough redundancy for the receiver to fix errors itself. ARQ detects errors and asks the sender to retransmit.

---

---

## 5. Flow Control and Sliding Window

**Q. What is flow control?**
Stopping a fast sender from overwhelming a slow receiver.

**Q. Stop-and-Wait ARQ?**
The sender sends one frame and waits for its ACK. If there is no ACK before the timeout, it resends. Frames use a 1-bit sequence number (0 and 1). It is simple, but link utilisation is poor when the propagation delay is long.

**Q. Efficiency of stop-and-wait?**
η = 1 / (1 + 2a), where a = propagation delay / transmission delay.

**Q. What is a sliding window protocol?**
The sender may send several frames (up to the window size) before waiting for ACKs. As ACKs arrive, the window slides forward. This keeps the pipe full (pipelining).

**Q. Go-Back-N vs Selective Repeat?**
| | Go-Back-N | Selective Repeat |
|---|---|---|
| Sender window | 2^m − 1 | 2^(m−1) |
| Receiver window | 1 (accepts only in order) | Same as sender |
| On loss | Resends the lost frame and **every frame after it** | Resends **only the lost frame** |
| ACK | Cumulative | Individual (plus NAK) |
| Receiver buffer | Not needed | Needed (out-of-order frames are buffered) |
| Complexity | Simpler | More complex |

**Q. What does your program demonstrate?**
Go-Back-N with 10 frames and window size 4. Frame 5 is lost, so the receiver discards frames 6 and 7 as out of order, the sender times out and resends 5, 6, 7 and 8. ACK 6 is lost, but ACK 7 is cumulative and covers it, so nothing is resent. In total, 13 transmissions deliver 10 frames.

**Q. What is a cumulative ACK?**
ACK n means "all frames up to n have been received". A later ACK can therefore make up for a lost earlier one.

**Q. Why is the GBN window limited to 2^m − 1?**
With a window of 2^m, if all ACKs are lost the receiver cannot tell retransmitted old frames from new frames with the same sequence numbers.

**Q. What is piggybacking?**
Carrying the ACK inside a data frame going the other way, to save bandwidth.

**Q. What is a timeout and how is it chosen?**
A timer started when a frame is sent. If it expires before the ACK arrives, the frame is resent. It should be a little more than the RTT; TCP calculates it adaptively.

**Q. Does TCP use sliding window?**
Yes, a byte-oriented one. The receiver advertises its window size (rwnd) for flow control, and a congestion window (cwnd) limits sending for congestion control.

**Q. Duplicate frames: how are they handled?**
Sequence numbers let the receiver spot a duplicate. It discards the duplicate but ACKs it again, in case the first ACK was lost.

---

---

## 6. MAC Sublayer and LAN

**Q. Why is a MAC protocol needed?**
To decide who transmits on a shared medium.

**Q. ALOHA?**
Pure ALOHA sends whenever it has data, with a maximum efficiency of 18.4%. Slotted ALOHA sends only at slot boundaries, with a maximum efficiency of 36.8%.

**Q. CSMA/CD?**
Carrier Sense Multiple Access with Collision Detection, used in wired Ethernet. A station listens before sending; if a collision happens it stops, sends a jam signal and waits a random time (binary exponential backoff).

**Q. CSMA/CA?**
Collision Avoidance, used in Wi-Fi, where collisions cannot be detected while transmitting. It uses IFS gaps, random backoff, ACKs and optionally RTS/CTS.

**Q. Ethernet frame format?**
Preamble (7) + SFD (1) + Destination MAC (6) + Source MAC (6) + Type/Length (2) + Data (46–1500) + CRC (4). The minimum frame is 64 bytes and the maximum is 1518.

**Q. Why does Ethernet have a minimum frame size?**
So that a collision can be detected before the sender finishes transmitting.

**Q. What is a MAC address?**
A 48-bit hardware address, such as `08:00:27:4e:66:a1`. The first 24 bits are the OUI (manufacturer). The broadcast MAC is `ff:ff:ff:ff:ff:ff`.

**Q. How does a switch learn MAC addresses?**
It records the **source** MAC of each incoming frame against the port it arrived on (the MAC table). If the destination is unknown, it floods the frame to all other ports.

**Q. What is a VLAN?**
A Virtual LAN: one switch is split logically into separate broadcast domains.

---

---

## 7. Network Layer and IP Addressing

**Q. IPv4 address size and format?**
32 bits, written in dotted decimal, e.g. 192.168.1.10.

**Q. Classful addressing ranges?**
| Class | First octet | Default mask | Use |
|---|---|---|---|
| A | 1–126 | 255.0.0.0 (/8) | Large networks |
| B | 128–191 | 255.255.0.0 (/16) | Medium |
| C | 192–223 | 255.255.255.0 (/24) | Small |
| D | 224–239 | – | Multicast |
| E | 240–255 | – | Reserved |
127.x.x.x is loopback.

**Q. Private IP ranges?**
10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16. They are not routed on the Internet and need NAT.

**Q. What is a subnet mask?**
It marks which bits are the network part (1s) and which are the host part (0s). Network address = IP AND mask.

**Q. Hosts in a /24?**
2⁸ − 2 = 254. One address is the network address and one is the broadcast address.

**Q. What is CIDR?**
Classless Inter-Domain Routing, which uses any prefix length (/n). It saves addresses and allows route aggregation (supernetting).

**Q. What is subnetting? Example?**
Borrowing host bits to make smaller networks. Splitting 192.168.1.0/24 into 4 subnets gives /26 networks of 62 hosts each: .0, .64, .128, .192.

**Q. What is NAT?**
Network Address Translation. The router swaps private source IP:port for its public IP:port, so many hosts can share one public IP.

**Q. IPv4 header fields?**
Version, IHL, Type of Service/DSCP, Total Length, Identification, Flags, Fragment Offset, TTL, Protocol, Header Checksum, Source IP, Destination IP, Options. The minimum header is 20 bytes.

**Q. What is TTL and why is it needed?**
Time To Live. Each router decrements it, and when it reaches 0 the packet is dropped and an ICMP "Time Exceeded" is sent. It stops packets looping forever, and traceroute relies on it.

**Q. What is fragmentation?**
Splitting a packet larger than the link's MTU into fragments. The Identification, Flags (DF, MF) and Fragment Offset fields are used to reassemble it at the destination.

**Q. IPv6?**
128-bit addresses written in hex, e.g. `2001:db8::1`. It has no broadcast (uses multicast), a simpler fixed 40-byte header, no fragmentation by routers, and built-in autoconfiguration.

**Q. What is ARP?**
Address Resolution Protocol, which maps IP to MAC on a LAN. The host broadcasts "Who has 192.168.1.1? Tell 192.168.1.10" and the owner replies with its MAC by unicast. The result is cached; see it with `arp -a`.

**Q. RARP, proxy ARP and gratuitous ARP?**
RARP maps MAC to IP (obsolete, replaced by DHCP). With proxy ARP, a router answers on behalf of another network. A gratuitous ARP is a host announcing its own IP, which also detects duplicate IPs.

**Q. What is ICMP?**
Internet Control Message Protocol, which carries error and diagnostic messages: Echo Request/Reply (ping), Destination Unreachable, Time Exceeded (traceroute), Redirect.

**Q. How does ping work?**
It sends ICMP Echo Request (type 8) and waits for Echo Reply (type 0), measuring RTT, TTL and loss.

**Q. How does traceroute work?**
It sends packets with TTL = 1, 2, 3, ... Each router where the TTL reaches 0 replies with ICMP Time Exceeded, which reveals the path hop by hop.

**Q. What is DHCP?**
Dynamic Host Configuration Protocol. It assigns an IP, mask, gateway and DNS server automatically, using DORA: Discover, Offer, Request, Acknowledge. It runs over UDP ports 67 (server) and 68 (client).

**Q. What is a default gateway?**
The router a host sends packets to when the destination is not on its own subnet. It is the `default` / `0.0.0.0` line in `ip route` and `netstat -rn`.

---

---

## 8. Routing

**Q. Routing vs forwarding?**
Routing builds the routing table, choosing paths across the network (control plane). Forwarding moves each packet to the right output port using that table (data plane).

**Q. Static vs dynamic routing?**
Static routes are configured manually. Dynamic routes are learned automatically through routing protocols and adapt to changes.

**Q. What is Dijkstra's algorithm?**
A greedy algorithm that finds the shortest paths from one source to all nodes in a graph with non-negative weights. It repeatedly picks the unvisited node with the smallest distance and relaxes its edges.

**Q. What is relaxation?**
If `dist[u] + w(u,v) < dist[v]`, then set `dist[v] = dist[u] + w(u,v)` and `prev[v] = u`.

**Q. Complexity of Dijkstra?**
O(V²) with an array (as in our program), O((V + E) log V) with a binary heap.

**Q. Why can't Dijkstra handle negative edges?**
Once a node is finalised its distance is never updated again, but a negative edge found later could make it shorter. Bellman-Ford handles negative edges.

**Q. In your program, what is the shortest path from A to E?**
A → C → F → E, with cost 9 + 2 + 9 = 20.

**Q. How do you print the path?**
Store `prev[]` (the predecessor of each node) and follow it backwards from the destination to the source, then reverse it.

**Q. What is link-state routing?**
Each router floods its link costs (LSAs) to every router, so all routers know the whole map, and each runs Dijkstra on it. Example: **OSPF**, IS-IS.

**Q. What is distance vector routing?**
Each router keeps a vector of its best-known distance to every destination and shares it **only with its neighbours**, periodically. On receiving a vector it applies Bellman-Ford: D(x,y) = min over neighbours v of {c(x,v) + D(v,y)}. Example: **RIP**.

**Q. What does convergence mean?**
All routers have consistent, final tables, and a further exchange changes nothing. In our program that happens after 3 iterations, and the third round makes no changes.

**Q. What is in a DV routing table?**
Destination, cost (distance) and next hop.

**Q. What is the count-to-infinity problem?**
In DV, when a link fails, routers can keep learning wrong routes from each other and increase the cost by 1 each round, slowly "counting to infinity". Good news travels fast, bad news travels slowly.

**Q. Solutions to count-to-infinity?**
- Define infinity as a small number (16 in RIP).
- **Split horizon**: don't advertise a route back to the neighbour you learned it from.
- **Poison reverse**: advertise such routes back with cost ∞.
- Triggered updates and hold-down timers.

**Q. Distance vector vs link state?**
| | Distance Vector | Link State |
|---|---|---|
| Knowledge | Only neighbours' vectors | Full topology |
| Algorithm | Bellman-Ford | Dijkstra |
| Shares with | Neighbours only | All routers (flooding) |
| Convergence | Slow, count-to-infinity | Fast |
| Resources | Low CPU and memory | Higher |
| Example | RIP | OSPF |

**Q. RIP facts?**
Distance vector, metric = hop count, max 15 hops (16 = unreachable), updates every 30 s, runs over UDP port 520.

**Q. OSPF facts?**
Link state, metric = cost (based on bandwidth), hierarchical areas (area 0 is the backbone), runs directly over IP (protocol 89).

**Q. What is BGP?**
Border Gateway Protocol, a **path vector** protocol that routes **between autonomous systems** (between ISPs) on the Internet. It runs over TCP port 179.

**Q. What is an Autonomous System?**
A group of networks under one administration. IGPs (RIP, OSPF) are used inside an AS; an EGP (BGP) is used between ASes.

**Q. Longest prefix match?**
When several routes match a destination, the router picks the one with the longest mask, which is the most specific.

---

---

## 11. Network Security (basics)

**Q. Goals of security?**
CIA: Confidentiality, Integrity, Availability. Also authentication and non-repudiation.

**Q. Symmetric vs asymmetric encryption?**
Symmetric encryption uses one shared key (AES, DES): it is fast, but the key must be distributed. Asymmetric encryption uses a public and private key pair (RSA, ECC): it is slower, and solves key distribution.

**Q. What is a firewall?**
A device or software that filters traffic by rules (IP, port, protocol, state). It can make ping fail even when the host is up.

**Q. What is SSL/TLS?**
A protocol that encrypts data between client and server, used in HTTPS. It uses certificates to authenticate the server.

**Q. What is a digital signature?**
A hash of the message encrypted with the sender's private key. It proves who sent the message and that it was not changed.

**Q. Common attacks?**
DoS/DDoS, man-in-the-middle, ARP spoofing, IP spoofing, phishing, sniffing.

---

---

## 13. Quick Rapid-Fire

- Layer of a switch? **2**. Router? **3**. Hub? **1**.
- Size of a MAC address? **48 bits**. IPv4? **32**. IPv6? **128**. Port? **16**.
- Protocol with no handshake? **UDP**.
- Protocol that maps IP to MAC? **ARP**.
- Protocol used by ping? **ICMP**.
- Port of DNS? **53**. HTTP? **80**. HTTPS? **443**. SSH? **22**. Telnet? **23**.
- HDLC flag? **01111110**.
- PPP flag and escape? **0x7E, 0x7D**.
- CRC used in Ethernet? **CRC-32**.
- RIP's infinity? **16**.
- Algorithm used by OSPF? **Dijkstra**. By RIP? **Bellman-Ford**.
- Max hosts in a /26? **62**.
- Default TTL on Linux? **64**. Windows? **128**.
- Ethernet MTU? **1500 bytes**.
- Minimum Ethernet frame? **64 bytes**.
- Go-Back-N receiver window? **1**.
- TCP header minimum? **20 bytes**. UDP header? **8 bytes**.
- Which layer does encryption belong to in OSI? **Presentation**.
