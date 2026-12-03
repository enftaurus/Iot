# Set 8 (a) - TCP Echo Client
# Run in two or more terminals at the same time:  python3 client.py  [server_ip]
# Type messages; type 'exit' to quit.
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = 5008

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
print("Connected to server", HOST, PORT, "- type 'exit' to quit")

while True:
    msg = input("Msg: ")
    if msg == "exit":
        break
    if msg == "":
        continue
    client.sendall(msg.encode())
    print("Echo:", client.recv(1024).decode())

client.close()
