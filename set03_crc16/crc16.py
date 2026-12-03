# Set 3 (a) - 16-bit CRC Error Detection
# Run:  python3 crc16.py
#
# Generator polynomial: CRC-16-CCITT  x^16 + x^12 + x^5 + 1
#                       = 1 0001 0000 0010 0001  (17 bits)
# Method: modulo-2 (XOR) long division.

GENERATOR = "10001000000100001"     # 17 bits -> 16-bit CRC
DATA = "1101011011110010"           # hardcoded data word (16 bits)


def xor(a, b):
    """Bitwise XOR of two equal-length bit strings (ignoring the first bit)."""
    result = ""
    for i in range(1, len(b)):
        result += "0" if a[i] == b[i] else "1"
    return result


def mod2_div(dividend, divisor):
    """Return the remainder of modulo-2 division (length = len(divisor) - 1)."""
    n = len(divisor)
    temp = dividend[0:n]
    pos = n
    while pos < len(dividend):
        if temp[0] == "1":
            temp = xor(temp, divisor) + dividend[pos]
        else:
            temp = xor(temp, "0" * n) + dividend[pos]
        pos += 1
    # last step
    if temp[0] == "1":
        temp = xor(temp, divisor)
    else:
        temp = xor(temp, "0" * n)
    return temp


def sender(data):
    r = len(GENERATOR) - 1                     # 16
    padded = data + "0" * r                    # append 16 zeros
    crc = mod2_div(padded, GENERATOR)
    codeword = data + crc
    print("----- SENDER -----")
    print("Data             :", data)
    print("Generator        :", GENERATOR)
    print("Data + 16 zeros  :", padded)
    print("CRC (remainder)  :", crc, "  (hex 0x%04X)" % int(crc, 2))
    print("Transmitted frame:", codeword)
    return codeword


def receiver(codeword):
    rem = mod2_div(codeword, GENERATOR)
    print("----- RECEIVER -----")
    print("Received frame   :", codeword)
    print("Remainder        :", rem)
    if "1" in rem:
        print("Result           : ERROR DETECTED - frame discarded")
    else:
        print("Result           : NO ERROR - data accepted =", codeword[:-16])
    print()


# Case 1: frame reaches receiver unchanged
print("=== Case 1: No error ===")
frame = sender(DATA)
receiver(frame)

# Case 2: channel flips bit 3 (hardcoded error)
print("=== Case 2: Bit 3 flipped in channel ===")
bits = list(frame)
bits[3] = "1" if bits[3] == "0" else "0"
corrupted = "".join(bits)
receiver(corrupted)
