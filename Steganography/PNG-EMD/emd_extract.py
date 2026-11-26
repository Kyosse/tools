#!/usr/bin/env python3
"""
EMD (Exploiting Modification Direction) extractor.

Implements the extraction side of:
  Zhang & Wang, "Efficient Steganographic Embedding by Exploiting
  Modification Direction", IEEE Comm. Letters, 10(11), 2006.
  Equation (1): f(g1,...,gn) = [sum(gi * i)] mod (2n+1)

Each group of n consecutive pixels (along the x-axis, row by row,
no key / no permutation) yields one digit in base (2n+1). The secret
is recovered by packing a fixed number of base-(2n+1) digits per byte,
most significant digit first (big-endian), using the smallest digit
count DPB such that (2n+1)**DPB >= 256, so every byte value (0-255)
is representable.
"""

import argparse
import math
from PIL import Image


def extract_digits(img, n: int, nb_digits: int) -> list:
    if img.mode != "L":
        img = img.convert("L")
    px = img.load()
    width, _ = img.size
    base = 2 * n + 1
    groups_per_row = width // n

    digits = []
    for idx in range(nb_digits):
        row = idx // groups_per_row
        col = (idx % groups_per_row) * n
        group = [px[col + i, row] for i in range(n)]
        f = sum((i + 1) * group[i] for i in range(n)) % base
        digits.append(f)
    return digits


def digits_to_bytes(digits: list, base: int, nb_bytes: int, digits_per_byte: int) -> bytes:
    needed = nb_bytes * digits_per_byte
    if len(digits) < needed:
        raise ValueError(f"Not enough digits: need {needed}, got {len(digits)}")

    out = bytearray()
    for i in range(0, needed, digits_per_byte):
        value = 0
        for d in digits[i:i + digits_per_byte]:
            value = value * base + d
        out.append(value & 0xFF)
    return bytes(out)


def main():
    parser = argparse.ArgumentParser(description="EMD steganography extractor (Zhang & Wang)")
    parser.add_argument("image", help="Stego PNG/image path")
    parser.add_argument("-n", "--group-size", type=int, required=True,
                         help="Pixels per group (secret digit base = 2n+1)")
    parser.add_argument("-l", "--length", type=int, required=True,
                         help="Length of the hidden message in bytes/characters")
    parser.add_argument("-d", "--digits-per-byte", type=int,
                         help="Base-(2n+1) digits used to pack each byte, big-endian. "
                              "The paper does not fix this convention; default covers "
                              "the full 0-255 range (ceil(log_base(256))), but the embedder "
                              "may use fewer digits (e.g. when the message is pure ASCII). "
                              "Override if the default output looks garbled.")
    parser.add_argument("-o", "--output", help="Save raw extracted bytes to this file")
    args = parser.parse_args()

    img = Image.open(args.image)
    base = 2 * args.group_size + 1
    digits_per_byte = args.digits_per_byte or math.ceil(math.log(256, base))
    nb_digits = args.length * digits_per_byte

    digits = extract_digits(img, args.group_size, nb_digits)
    message = digits_to_bytes(digits, base, args.length, digits_per_byte)

    if args.output:
        with open(args.output, "wb") as f:
            f.write(message)
        print(f"[+] {len(message)} bytes written to {args.output}")

    try:
        print(message.decode("utf-8"))
    except UnicodeDecodeError:
        print(message.decode("latin-1"))


if __name__ == "__main__":
    main()
