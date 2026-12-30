import struct
import zlib

DATA = 0
ACK = 1

# sequence number (4 bytes), type (1 byte), CRC32 (4 bytes)
HEADER = struct.Struct("!IBI")


def make_packet(seqnum, kind, payload=b""):
    checksum = zlib.crc32(struct.pack("!IB", seqnum, kind) + payload)
    return HEADER.pack(seqnum, kind, checksum) + payload


def parse_packet(raw):
    """Return (seqnum, kind, payload), or None if the packet is corrupted."""
    if len(raw) < HEADER.size:
        return None
    seqnum, kind, checksum = HEADER.unpack_from(raw)
    payload = raw[HEADER.size:]
    if zlib.crc32(struct.pack("!IB", seqnum, kind) + payload) != checksum:
        return None
    return seqnum, kind, payload
