# Set 7 (a) - Iterative Echo Server using TCP
# Serves ONE client at a time; the next client waits in the listen queue.
# Run:  python3 server.py
import socket

HOST = "0.0.0.0"
PORT = 5007

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # TCP
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(5)
print("Iterative TCP echo server listening on port", PORT)

while True:                                  # serve clients one by one
    conn, addr = server.accept()
    print("Connected to", addr)
    while True:
        data = conn.recv(1024)
        if not data:                         # client closed connection
            break
        print("Received from", addr, ":", data.decode())
        conn.sendall(data)                   # echo back
    conn.close()
    print("Connection closed with", addr)
