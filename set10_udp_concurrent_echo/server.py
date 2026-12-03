# Set 10 (a) - Concurrent Echo Server using UDP
# Main loop only receives; each request is handled in its own thread,
# so a slow request does not block other clients.
# Run:  python3 server.py
import socket
import threading
import time

HOST = "0.0.0.0"
PORT = 5010


def handle_request(sock, data, addr):
    name = threading.current_thread().name
    print("[%s] request from %s : %s" % (name, addr, data.decode()))
    time.sleep(2)                    # simulate processing time
    sock.sendto(data, addr)          # echo back
    print("[%s] replied to %s" % (name, addr))


server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind((HOST, PORT))
print("Concurrent UDP echo server listening on port", PORT)

while True:
    data, addr = server.recvfrom(1024)
    threading.Thread(target=handle_request, args=(server, data, addr)).start()
