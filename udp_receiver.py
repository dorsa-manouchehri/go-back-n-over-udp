import argparse
import socket

from packet import parse_packet

# Stop after this many silent seconds, in case the EOT packet is lost
IDLE_TIMEOUT = 10


def main():
    parser = argparse.ArgumentParser(description="Unreliable UDP receiver")
    parser.add_argument("--port", type=int, default=12000)
    parser.add_argument("--output", default="data.txt")
    args = parser.parse_args()

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("0.0.0.0", args.port))
        with open(args.output, "wb") as target:
            print("waiting for data")
            while True:
                try:
                    raw, _ = sock.recvfrom(65535)
                except socket.timeout:
                    print("no EOT received, closing")
                    break
                sock.settimeout(IDLE_TIMEOUT)

                packet = parse_packet(raw)
                if packet is None:
                    print("corrupted packet dropped")
                    continue
                seqnum, _, payload = packet
                if payload == b"EOT":
                    print("received EOT")
                    break
                target.write(payload)
                print(f"received packet {seqnum}")


if __name__ == "__main__":
    main()
