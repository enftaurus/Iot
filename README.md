# Computer Networks Lab

Python 3 programs for the 10 CN lab sets. There are no external libraries, only `socket`, `threading` and `time`. Each folder has the code and a `commands.md` with:
- how to run the program
- real output
- part (b): each network command, with expected output and what every field means

Viva preparation for the whole syllabus is in [viva.md](viva.md).

| Set | Folder | Part (a) | Part (b) commands |
|---|---|---|---|
| 1 | `set01_bit_stuffing` | Bit stuffing / de-stuffing (TCP client-server) | ifconfig, arp -a, ping |
| 2 | `set02_byte_stuffing` | Byte/character stuffing / de-stuffing (TCP client-server) | netstat/ss -an, ifconfig/ip addr, ping |
| 3 | `set03_crc16` | 16-bit CRC (CCITT) generate + verify | ping, netstat -s, arp -a/ip neigh |
| 4 | `set04_sliding_window` | Sliding window (Go-Back-N) with lost frame + lost ACK | netstat/ss -an, ping -c 4, ifconfig/ip addr |
| 5 | `set05_dijkstra` | Dijkstra shortest paths (hardcoded 6-node graph) | ping, netstat -rn/ip route, arp -a/ip neigh |
| 6 | `set06_distance_vector` | Distance vector routing (hardcoded 5-router network) | netstat -rn/ip route, ping, ifconfig/ip addr |
| 7 | `set07_tcp_iterative_echo` | Iterative TCP echo server + client | netstat/ss -tan, telnet, ping |
| 8 | `set08_tcp_concurrent_echo` | Concurrent (threaded) TCP echo server, multiple clients | netstat/ss -tan, telnet, ifconfig/ip addr |
| 9 | `set09_udp_iterative_echo` | Iterative UDP echo server + client | netstat -anu/ss -uan, ping, arp -a |
| 10 | `set10_udp_concurrent_echo` | Concurrent (threaded) UDP echo server, multiple clients | netstat -anu/ss -uan, nslookup, dig |

## Running

Single-file programs (sets 3–6):
```
python3 crc16.py
```

Client-server programs (sets 1, 2, 7–10). Start the server first, then the client in another terminal:
```
python3 server.py
python3 client.py            # same machine
python3 client.py 192.168.1.10   # server on another machine
```
In sets 8 and 10, `python3 demo.py` starts 3 clients at once.

Each set uses its own port, 500N (set 1 = 5001 ... set 10 = 5010), so servers from different sets can run at the same time.

All inputs (data bits, graphs, cost matrices, lost frames, messages) are hardcoded at the top of each file. Edit them there if the examiner gives different values.
