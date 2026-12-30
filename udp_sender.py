import argparse
import socket

from packet import DATA, make_packet


def main():
    parser = argparse.ArgumentParser(description="Unreliable UDP sender")
    parser.add_argument("--host", default="11.0.0.2")
    parser.add_argument("--port", type=int, default=12000)
    parser.add_argument("--input", default="data.txt")
    args = parser.parse_args()

    address = (args.host, args.port)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        with open(args.input, "rb") as source:
            for seqnum, line in enumerate(source, start=1):
                sock.sendto(make_packet(seqnum, DATA, line), address)
                print(f"sent packet {seqnum}")
        # Lines keep their newline, so a line reading "EOT" is not mistaken for this
        sock.sendto(make_packet(0, DATA, b"EOT"), address)
        print("sent EOT")


if __name__ == "__main__":
    main()
