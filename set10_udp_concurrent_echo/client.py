# Set 10 (a) - UDP Echo Client
# Run several at the same time:
#     python3 client.py Client1
#     python3 client.py Client2
# Optional 2nd argument = server IP.
import socket
import sys
import time

NAME = sys.argv[1] if len(sys.argv) > 1 else "Client"
HOST = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1"
PORT = 5010

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client.settimeout(5)

for i in range(1, 4):
    msg = "%s message %d" % (NAME, i)
    start = time.time()
    client.sendto(msg.encode(), (HOST, PORT))
    try:
        reply, _ = client.recvfrom(1024)
        print("Echo: %s  (%.1fs)" % (reply.decode(), time.time() - start))
    except socket.timeout:
        print("No reply for", msg)

client.close()
