import argparse
import socket

from packet import ACK, DATA, make_packet, parse_packet

# After EOT, keep answering retransmissions until this many silent seconds
LINGER = 5


def receive_file(sock, target):
    expectedseqnum = 1
    ack = make_packet(0, ACK)
    finished = False

    while True:
        try:
            raw, address = sock.recvfrom(65535)
        except socket.timeout:
            return

        packet = parse_packet(raw)
        if packet is None:
            print("corrupted packet")
        else:
            seqnum, kind, payload = packet
            if kind == DATA and seqnum == expectedseqnum and not finished:
                if payload == b"EOT":
                    finished = True
                    target.flush()
                    sock.settimeout(LINGER)
                    print("received EOT")
                else:
                    target.write(payload)
                    print(f"delivered packet {seqnum}")
                ack = make_packet(expectedseqnum, ACK)
                expectedseqnum += 1
            else:
                print(f"discarded packet {seqnum}, expected {expectedseqnum}")

        # Always answer with the last packet received in order
        sock.sendto(ack, address)


def main():
    parser = argparse.ArgumentParser(description="Go-Back-N receiver")
    parser.add_argument("--port", type=int, default=12000)
    parser.add_argument("--output", default="data.txt")
    args = parser.parse_args()

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("0.0.0.0", args.port))
        with open(args.output, "wb") as target:
            print("waiting for data")
            receive_file(sock, target)


if __name__ == "__main__":
    main()
