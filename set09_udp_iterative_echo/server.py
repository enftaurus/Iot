# Set 9 (a) - Iterative Echo Server using UDP
# Handles one datagram at a time, in a single loop. No connection.
# Run:  python3 server.py
import socket

HOST = "0.0.0.0"
PORT = 5009

server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)    # UDP
server.bind((HOST, PORT))
print("Iterative UDP echo server listening on port", PORT)

while True:
    data, addr = server.recvfrom(1024)
    print("Received from", addr, ":", data.decode())
    server.sendto(data, addr)                # echo back to sender
