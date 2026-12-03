# Set 8 (a) - TCP Echo Client
# Open two or more terminals and run at the same time:
#     python3 client.py Client1
#     python3 client.py Client2
# Optional 2nd argument = server IP.
import socket
import sys
import time

NAME = sys.argv[1] if len(sys.argv) > 1 else "Client"
HOST = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1"
PORT = 5008

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
print(NAME, "connected to", HOST, PORT)

for i in range(1, 6):
    msg = "%s message %d" % (NAME, i)
    client.sendall(msg.encode())
    print("Echo:", client.recv(1024).decode())
    time.sleep(1)        # pause so the clients overlap at the server

client.close()
