# Set 2 (a) - Byte / Character Stuffing : SENDER / CLIENT
# Run after server:  python3 client.py  [server_ip]
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = 5002
FLAG = "F"   # flag byte marks start and end of frame
ESC = "E"    # escape byte

# Hardcoded data that contains both FLAG and ESC characters
DATA = "ABFCDEGHFEI"


def byte_stuff(data):
    """Put an ESC before every FLAG or ESC that appears inside the data."""
    result = ""
    for ch in data:
        if ch == FLAG or ch == ESC:
            result += ESC
        result += ch
    return result


stuffed = byte_stuff(DATA)
frame = FLAG + stuffed + FLAG

print("FLAG =", FLAG, " ESC =", ESC)
print("Original data  :", DATA)
print("After stuffing :", stuffed)
print("Frame sent     :", frame)

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
client.send(frame.encode())

reply = client.recv(1024).decode()
print("Server de-stuffed :", reply)
print("Match with original:", reply == DATA)
client.close()
