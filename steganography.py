#"""Steganography demo (LSB) with simple CLI.
#
#Usage examples:
#  python steganography.py embed --in vessel.png --out out.png --message "hello"
#  python steganography.py extract --in out.png --length 5
#
#Requirements: pip install opencv-python
#"""

import argparse
import os
import sys
import cv2  # pip install opencv-python


def spiltbyte(by):  # keep original name for compatibility
    """Split an 8-bit value into (3,3,2) bit groups."""
    first_three_bits = (by >> 5) & 0b111
    mid_three_bits = (by >> 2) & 0b111
    last_two_bits = by & 0b11
    return first_three_bits, mid_three_bits, last_two_bits


def merge_bits(bits):  # [3,0,1] => original byte
    return (((bits[0] << 3) | bits[1]) << 2) | bits[2]


def embed(vessel_image, target_image, payload_bytes):
    """Embed payload_bytes (iterable of ints 0..255) into vessel_image and save to target_image.

    This function uses BGR order (OpenCV) and stores bits as: red:3, green:3, blue:2.
    """
    mem_image = cv2.imread(vessel_image)
    if mem_image is None:
        raise FileNotFoundError(f"Could not read vessel image: {vessel_image}")

    height, width = mem_image.shape[:2]
    capacity = height * width
    payload = list(payload_bytes)
    size = len(payload)
    if size == 0:
        raise ValueError("Payload is empty")
    if size > capacity:
        raise ValueError(f"Payload size {size} bytes > image capacity {capacity} bytes")

    indx = 0
    r = 0
    while r < height and indx < size:
        c = 0
        while c < width and indx < size:
            val = int(payload[indx])
            bits = spiltbyte(val)

            # Free 2,3,3 bits of the pixel
            mem_image[r, c, 0] &= 0b11111100  # blue band (clear last 2)
            mem_image[r, c, 1] &= 0b11111000  # green band (clear last 3)
            mem_image[r, c, 2] &= 0b11111000  # red band (clear last 3)

            # Merge the bits into the bands
            mem_image[r, c, 0] |= bits[2]  # blue band (2 bits)
            mem_image[r, c, 1] |= bits[1]  # green band (3 bits)
            mem_image[r, c, 2] |= bits[0]  # red band (3 bits)

            indx += 1
            c += 1
        r += 1

    # save back the image (PNG recommended)
    ok = cv2.imwrite(target_image, mem_image)
    if not ok:
        raise IOError(f"Failed to write target image: {target_image}")


def extract(emb_image, qty_to_extract):
    mem_img = cv2.imread(emb_image)
    if mem_img is None:
        raise FileNotFoundError(f"Could not read embedded image: {emb_image}")

    height, width = mem_img.shape[:2]
    capacity = height * width
    if qty_to_extract <= 0:
        raise ValueError("qty_to_extract must be positive")
    if qty_to_extract > capacity:
        raise ValueError(f"Requested {qty_to_extract} bytes but capacity is {capacity}")

    indx = 0
    buffer = []
    masks = [0b111, 0b111, 0b11]  # red (3), green (3), blue (2)
    while indx < qty_to_extract:
        r = indx // width
        c = indx % width
        temp = []
        for i in range(3):  # i=0 -> red, 1->green, 2->blue
            channel = 2 - i
            temp.append(int(mem_img[r, c, channel]) & masks[i])

        buffer.append(merge_bits(temp))
        indx += 1

    return buffer


def _parse_args():
    p = argparse.ArgumentParser(description="Simple LSB steganography demo")
    sub = p.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("embed", help="Embed a message into an image")
    e.add_argument("--in", "-i", dest="vessel", required=True, help="Path to vessel image")
    e.add_argument("--out", "-o", dest="out", required=True, help="Path to output image (PNG recommended)")
    grp = e.add_mutually_exclusive_group(required=True)
    grp.add_argument("--message", "-m", help="Message to embed (text)")
    grp.add_argument("--file", "-f", help="Path to binary file to embed")

    x = sub.add_parser("extract", help="Extract bytes from an embedded image")
    x.add_argument("--in", "-i", dest="infile", required=True, help="Embedded image path")
    x.add_argument("--length", "-l", dest="length", type=int, required=True, help="Number of bytes to extract")
    x.add_argument("--out-file", dest="out_file", help="Optional path to write extracted bytes")

    return p.parse_args()


def main():
    args = _parse_args()
    try:
        if args.cmd == "embed":
            vessel = args.vessel
            target = args.out
            if args.message is not None:
                payload = list(args.message.encode("utf-8"))
            else:
                # read binary file
                with open(args.file, "rb") as fh:
                    payload = list(fh.read())

            embed(vessel, target, payload)
            print(f"Embedded {len(payload)} bytes into {target} (output saved).")

        elif args.cmd == "extract":
            out = extract(args.infile, args.length)
            print("Extracted bytes:", out)
            # try to decode as utf-8 for convenience
            try:
                b = bytes(out)
                text = b.decode("utf-8")
                print("Decoded text:\n", text)
            except Exception:
                pass
            if args.out_file:
                with open(args.out_file, "wb") as fh:
                    fh.write(bytes(out))
                print(f"Wrote extracted bytes to {args.out_file}")

    except Exception as exc:
        print("Error:", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
