# Set 1 (a) - Bit De-stuffing : RECEIVER / SERVER
# Run this first:  python3 server.py
import socket

HOST = "0.0.0.0"
PORT = 5001
FLAG = "01111110"


def bit_destuff(stuffed):
    """Remove the 0 that the sender inserted after every five consecutive 1s."""
    result = ""
    count = 0
    i = 0
    while i < len(stuffed):
        bit = stuffed[i]
        result += bit
        if bit == "1":
            count += 1
            if count == 5:
                i += 1          # skip the stuffed 0
                count = 0
        else:
            count = 0
        i += 1
    return result


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(1)
print("Server waiting on port", PORT, "...")

conn, addr = server.accept()
print("Connected to", addr)

frame = conn.recv(1024).decode()
print("Received frame        :", frame)

# 1. remove the starting and ending flag
stuffed = frame[len(FLAG):-len(FLAG)]
print("After removing flags  :", stuffed)

# 2. de-stuff
original = bit_destuff(stuffed)
print("After de-stuffing     :", original)

conn.send(original.encode())   # send back so client can verify
conn.close()
server.close()
