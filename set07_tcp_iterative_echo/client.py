# Set 7 (a) - TCP Echo Client
# Run:  python3 client.py  [server_ip]
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = 5007
MESSAGES = ["Hello", "Computer Networks", "TCP echo test", "bye"]

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
print("Connected to server", HOST, PORT)

for msg in MESSAGES:
    client.sendall(msg.encode())
    reply = client.recv(1024).decode()
    print("Sent:", msg, "| Echo:", reply)

client.close()
