# Set 9 (a) - UDP Echo Client
# Run:  python3 client.py  [server_ip]
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = 5009
MESSAGES = ["Hello", "Computer Networks", "UDP echo test", "bye"]

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client.settimeout(2)       # UDP is unreliable, so don't wait forever

for msg in MESSAGES:
    client.sendto(msg.encode(), (HOST, PORT))
    try:
        reply, _ = client.recvfrom(1024)
        print("Sent:", msg, "| Echo:", reply.decode())
    except socket.timeout:
        print("Sent:", msg, "| no reply (timeout)")

client.close()
