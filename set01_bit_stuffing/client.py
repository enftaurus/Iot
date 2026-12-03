# Set 1 (a) - Bit Stuffing : SENDER / CLIENT
# Run after server:  python3 client.py  [server_ip]
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = 5001
FLAG = "01111110"

# Hardcoded data (contains runs of 1s so stuffing is visible)
DATA = "0111111101111110111110"


def bit_stuff(data):
    """Insert a 0 after every five consecutive 1s."""
    result = ""
    count = 0
    for bit in data:
        result += bit
        if bit == "1":
            count += 1
            if count == 5:
                result += "0"   # stuffed bit
                count = 0
        else:
            count = 0
    return result


stuffed = bit_stuff(DATA)
frame = FLAG + stuffed + FLAG

print("Original data   :", DATA)
print("After stuffing  :", stuffed)
print("Frame sent      :", frame)
print("Bits added      :", len(stuffed) - len(DATA))

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
client.send(frame.encode())

reply = client.recv(1024).decode()
print("Server de-stuffed:", reply)
print("Match with original:", reply == DATA)
client.close()
