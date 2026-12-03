# Set 10 - Concurrent Echo Server (UDP, multi-threaded)

## Question
> a) Write a Concurrent Echo Server program using UDP sockets. Demonstrate handling requests from multiple clients.
> b) Execute and explain the output of any two or more of: `netstat -anu` (or `ss -uan`), `nslookup <domain name>`, `dig <domain name>`

## Part (a): Program

Files: `client.py`, `demo.py`, `server.py`

**Concurrent UDP server:** there is only one socket. The main loop calls `recvfrom()`, and each datagram is handed to a **new thread** that processes it (a 2-second `sleep` simulates work) and replies with `sendto()`. The main loop goes straight back to `recvfrom()`.

**Proof of concurrency:** 3 clients each get their reply in ~2.0 s. An iterative server would make the third client wait ~6 s (2 + 2 + 2). The server log shows several threads with requests in progress at once.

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
Concurrent UDP echo server listening on port 5010
[Thread-1 (handle_request)] request from ('127.0.0.1', 50005) : Client2 message 1
[Thread-2 (handle_request)] request from ('127.0.0.1', 45557) : Client3 message 1
[Thread-3 (handle_request)] request from ('127.0.0.1', 49120) : Client1 message 1
[Thread-1 (handle_request)] replied to ('127.0.0.1', 50005)
[Thread-2 (handle_request)] replied to ('127.0.0.1', 45557)
[Thread-4 (handle_request)] request from ('127.0.0.1', 50005) : Client2 message 2
[Thread-5 (handle_request)] request from ('127.0.0.1', 45557) : Client3 message 2
[Thread-3 (handle_request)] replied to ('127.0.0.1', 49120)
[Thread-6 (handle_request)] request from ('127.0.0.1', 49120) : Client1 message 2
[Thread-4 (handle_request)] replied to ('127.0.0.1', 50005)[Thread-5 (handle_request)] replied to ('127.0.0.1', 45557)
[Thread-7 (handle_request)] request from ('127.0.0.1', 45557) : Client3 message 3

[Thread-8 (handle_request)] request from ('127.0.0.1', 50005) : Client2 message 3
[Thread-6 (handle_request)] replied to ('127.0.0.1', 49120)
[Thread-9 (handle_request)] request from ('127.0.0.1', 49120) : Client1 message 3
[Thread-7 (handle_request)] replied to ('127.0.0.1', 45557)
[Thread-8 (handle_request)] replied to ('127.0.0.1', 50005)
[Thread-9 (handle_request)] replied to ('127.0.0.1', 49120)
```

### Output (client terminal)
```
Echo: Client2 message 1  (2.0s)
Echo: Client3 message 1  (2.0s)
Echo: Client1 message 1  (2.0s)
Echo: Client2 message 2  (2.0s)Echo: Client3 message 2  (2.0s)

Echo: Client1 message 2  (2.0s)
Echo: Client3 message 3  (2.0s)
Echo: Client2 message 3  (2.0s)
Echo: Client1 message 3  (2.0s)
```

---

## Part (b): Commands

### `netstat -anu` / `ss -uan` while the UDP server is running
`-u` = UDP sockets only, `-a` all, `-n` numeric.

```
$ netstat -anu
Active Internet connections (servers and established)
Proto Recv-Q Send-Q Local Address           Foreign Address         State
udp        0      0 0.0.0.0:5010            0.0.0.0:*
udp        0      0 127.0.0.53:53           0.0.0.0:*
udp        0      0 0.0.0.0:68              0.0.0.0:*
udp        0      0 0.0.0.0:5353            0.0.0.0:*
```
```
$ ss -uan
State    Recv-Q  Send-Q   Local Address:Port    Peer Address:Port
UNCONN   0       0              0.0.0.0:5010         0.0.0.0:*
UNCONN   0       0        127.0.0.53%lo:53           0.0.0.0:*
UNCONN   0       0              0.0.0.0:68           0.0.0.0:*
UNCONN   0       0              0.0.0.0:5353         0.0.0.0:*
```

| What you see | Explanation |
|---|---|
| `0.0.0.0:5010` | Our UDP echo server, bound to all interfaces |
| `State` empty / `UNCONN` | UDP is **connectionless**: no LISTEN, no ESTABLISHED, no handshake. The server socket just receives datagrams from anyone |
| `Foreign Address 0.0.0.0:*` | Not tied to any peer; every `recvfrom()` returns the sender's address |
| No extra line per client | Unlike TCP, clients do not create new sockets on the server side; one socket serves all |
| `Recv-Q` | Datagrams waiting to be read; it grows if the server is slow |
| `:53` | DNS (systemd-resolved stub) |
| `:68` | DHCP client |
| `:5353` | mDNS (Avahi/Bonjour) |

The client socket appears only while the client runs, for example `udp 0 0 0.0.0.0:39802 0.0.0.0:*`, on an ephemeral port.

### `nslookup <domain name>`
Queries DNS to translate a domain name to IP addresses.

```
$ nslookup google.com
Server:         127.0.0.53
Address:        127.0.0.53#53

Non-authoritative answer:
Name:   google.com
Address: 142.250.183.14
Name:   google.com
Address: 2404:6800:4009:82a::200e
```

| Field | Meaning |
|---|---|
| `Server` / `Address ...#53` | DNS resolver queried and its port (53, normally UDP) |
| `Non-authoritative answer` | Reply came from a resolver's **cache**, not from google.com's own (authoritative) name server |
| `Address: 142.250...` | IPv4 address (**A** record) |
| `Address: 2404:...` | IPv6 address (**AAAA** record) |

Variations:
- `nslookup -type=mx gmail.com` lists mail servers.
- `nslookup -type=ns google.com` lists authoritative name servers.
- `nslookup 8.8.8.8` does a reverse lookup (PTR record).
- `nslookup google.com 8.8.8.8` queries a specific DNS server.

`** server can't find xyz.abc: NXDOMAIN` means the domain does not exist.

### `dig <domain name>`
DNS lookup tool with full detail (Domain Information Groper). If it is missing: `sudo apt install dnsutils`.

```
$ dig google.com

; <<>> DiG 9.18.18 <<>> google.com
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 41862
;; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags:; udp: 65494
;; QUESTION SECTION:
;google.com.                    IN      A

;; ANSWER SECTION:
google.com.             156     IN      A       142.250.183.14

;; Query time: 12 msec
;; SERVER: 127.0.0.53#53(127.0.0.53) (UDP)
;; WHEN: Thu Dec 03 10:15:22 IST 2026
;; MSG SIZE  rcvd: 55
```

| Part | Meaning |
|---|---|
| `status: NOERROR` | Query succeeded (`NXDOMAIN` = no such domain, `SERVFAIL` = server failure) |
| `id: 41862` | Query ID, used to match the reply to the request |
| `flags: qr rd ra` | qr = this is a response, rd = recursion desired, ra = recursion available (`aa` = authoritative answer) |
| `QUESTION SECTION` | What we asked: the `A` (IPv4) record of google.com, class `IN` (Internet) |
| `ANSWER SECTION` | name, **TTL** (156 s it may stay cached), class, type, value (the IP) |
| `Query time` | Time taken; run it again and it is ~0 ms because the answer is cached |
| `SERVER ... (UDP)` | DNS server used; DNS normally runs over **UDP port 53** |
| `MSG SIZE rcvd` | Size of the reply in bytes |

Useful forms:
- `dig +short google.com` prints just the IP.
- `dig google.com MX` / `NS` / `AAAA` queries other record types.
- `dig -x 8.8.8.8` does a reverse lookup.
- `dig @8.8.8.8 google.com` asks a specific server.
- `dig +trace google.com` follows the full chain: root, then .com, then google's name servers.
