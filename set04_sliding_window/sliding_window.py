# Set 4 (a) - Sliding Window Protocol (Go-Back-N ARQ) simulation
# Run:  python3 sliding_window.py
#
# Shows frame transmission, cumulative ACKs, a lost frame (timeout ->
# Go-Back-N retransmission) and a lost ACK (covered by a later ACK).

TOTAL_FRAMES = 10
WINDOW_SIZE = 4

# Hardcoded channel errors (each happens only the first time)
LOST_FRAMES = {5}     # frame 5 is lost the first time it is sent
LOST_ACKS = {6}       # ACK for frame 6 is lost the first time

base = 0              # oldest frame not yet acknowledged
expected = 0          # receiver: next in-order frame it wants
round_no = 0
total_sent = 0

print("Total frames =", TOTAL_FRAMES, " Window size =", WINDOW_SIZE)
print("Frames to lose:", LOST_FRAMES, " ACKs to lose:", LOST_ACKS)

while base < TOTAL_FRAMES:
    round_no += 1
    end = min(base + WINDOW_SIZE, TOTAL_FRAMES)
    print("\n--- Round %d : window [%d .. %d] ---" % (round_no, base, end - 1))

    # Sender transmits every frame in the window
    for i in range(base, end):
        print("Sender   : sent frame", i)
        total_sent += 1

    # Receiver processes frames in arrival order
    last_ack = base - 1          # highest ACK the sender receives this round
    for i in range(base, end):
        if i in LOST_FRAMES:
            LOST_FRAMES.remove(i)
            print("Channel  : frame", i, "LOST")
            continue
        if i != expected:
            print("Receiver : frame", i, "out of order (expected %d) -> discarded" % expected)
            continue
        print("Receiver : frame", i, "received, sending ACK", i)
        expected += 1
        if i in LOST_ACKS:
            LOST_ACKS.remove(i)
            print("Channel  : ACK", i, "LOST")
        else:
            print("Sender   : got ACK", i, "(cumulative - frames <= %d confirmed)" % i)
            last_ack = i

    # Slide the window
    base = last_ack + 1
    if base < end:
        print("Sender   : TIMEOUT for frame", base,
              "-> Go-Back-N, retransmit from frame", base)
    else:
        print("Sender   : window slides to", base)

print("\nAll", TOTAL_FRAMES, "frames delivered.")
print("Frames transmitted (incl. retransmissions):", total_sent)
