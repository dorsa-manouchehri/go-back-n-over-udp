import argparse
import socket
import time

from packet import ACK, DATA, make_packet, parse_packet

WINDOW_SIZE = 4
TIMEOUT = 0.5
MAX_TIMEOUTS = 50


def load_packets(path):
    with open(path, "rb") as source:
        payloads = source.readlines()
    payloads.append(b"EOT")
    return [make_packet(seq, DATA, data) for seq, data in enumerate(payloads, start=1)]


def send_file(sock, address, packets):
    base = 1
    nextseqnum = 1
    last = len(packets)
    deadline = 0.0
    timeouts = 0

    while base <= last:
        while nextseqnum < base + WINDOW_SIZE and nextseqnum <= last:
            sock.sendto(packets[nextseqnum - 1], address)
            print(f"sent packet {nextseqnum}")
            if base == nextseqnum:
                deadline = time.monotonic() + TIMEOUT
            nextseqnum += 1

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            timeouts += 1
            if timeouts > MAX_TIMEOUTS:
                raise SystemExit("receiver not responding, giving up")
            print(f"timeout, resending {base} to {nextseqnum - 1}")
            for seqnum in range(base, nextseqnum):
                sock.sendto(packets[seqnum - 1], address)
            deadline = time.monotonic() + TIMEOUT
            continue

        sock.settimeout(remaining)
        try:
            raw, _ = sock.recvfrom(65535)
        except socket.timeout:
            continue

        packet = parse_packet(raw)
        if packet is None:
            continue
        acknum, kind, _ = packet
        # ACKs are cumulative; old duplicates must not move the window back
        if kind == ACK and acknum >= base:
            print(f"received ACK {acknum}")
            base = acknum + 1
            deadline = time.monotonic() + TIMEOUT
            timeouts = 0


def main():
    parser = argparse.ArgumentParser(description="Go-Back-N sender")
    parser.add_argument("--host", default="11.0.0.2")
    parser.add_argument("--port", type=int, default=12000)
    parser.add_argument("--input", default="data.txt")
    args = parser.parse_args()

    packets = load_packets(args.input)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        send_file(sock, (args.host, args.port), packets)
    print("transfer complete")


if __name__ == "__main__":
    main()
