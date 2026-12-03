# Set 8 (a) - Concurrent Echo Server using TCP (one thread per client)
# Run:  python3 server.py
import socket
import threading

HOST = "0.0.0.0"
PORT = 5008


def handle_client(conn, addr):
    name = threading.current_thread().name
    print("[%s] connected to %s  (active clients: %d)"
          % (name, addr, threading.active_count() - 1))
    while True:
        data = conn.recv(1024)
        if not data:
            break
        print("[%s] from %s : %s" % (name, addr, data.decode()))
        conn.sendall(data)                   # echo back
    conn.close()
    print("[%s] connection closed with %s" % (name, addr))


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(5)
print("Concurrent TCP echo server listening on port", PORT)

while True:
    conn, addr = server.accept()
    t = threading.Thread(target=handle_client, args=(conn, addr))
    t.start()
