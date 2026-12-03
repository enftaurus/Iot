# Set 10 (a) - UDP Echo Client
# Run in two or more terminals at the same time:  python3 client.py  [server_ip]
# Type messages; type 'exit' to quit.
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = 5010

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client.settimeout(5)       # UDP is unreliable, so don't wait forever
print("Sending to", HOST, PORT, "- type 'exit' to quit")

while True:
    msg = input("Msg: ")
    if msg == "exit":
        break
    if msg == "":
        continue
    client.sendto(msg.encode(), (HOST, PORT))
    try:
        reply, _ = client.recvfrom(1024)
        print("Echo:", reply.decode())
    except socket.timeout:
        print("No reply (timeout)")

client.close()
