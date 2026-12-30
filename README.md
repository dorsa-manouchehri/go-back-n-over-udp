# Reliable data transfer over UDP (Go-Back-N)

Lab 3 of TTM4191 / IIKT2105 at NTNU: an unreliable UDP file transfer as a baseline, a Go-Back-N protocol on top of UDP, and a Wireshark study of TCP.

Group 21B: Aleksander Holmen Engås, Dorsa Manouchehri, Bjørg Amalie Sjølie Aanesen.

The code here is a reimplementation of the lab tasks, written after the course with AI assistance. It is not the code originally submitted.

## Files

| File | Contents |
|---|---|
| `packet.py` | Packet format: sequence number, type and CRC32 checksum |
| `udp_sender.py`, `udp_receiver.py` | Baseline with no acknowledgements or retransmission |
| `gbn_sender.py`, `gbn_receiver.py` | Go-Back-N (window 4, timeout 0.5 s) |
| `data.txt` | Sample input |

## Running it

Requires Python 3 and no extra packages.

On one machine, in two terminals:

```bash
python3 gbn_receiver.py --output received.txt
python3 gbn_sender.py --host 127.0.0.1
```

In the lab topology (sender 10.0.0.2, traffic-control node, receiver 11.0.0.2), run `python3 gbn_receiver.py` on the receiver and `python3 gbn_sender.py` on the sender.

Impairments are added on the traffic-control node with `tc`:

```bash
tc qdisc add dev eth1 root netem loss 50%
tc qdisc add dev eth1 root netem corrupt 50%
tc qdisc add dev eth1 root netem delay 2s
tc qdisc del dev eth1 root
```

Run one `add` at a time, and `del` before the next. These affect data packets going to the receiver, not the returning ACKs.

## Behaviour

- **Baseline UDP:** lost or corrupted packets are simply missing from the output.
- **Go-Back-N:** the receiver accepts only in-order packets and repeats its last ACK otherwise. On timeout the sender resends the whole window. EOT is sequenced and acknowledged like any other packet.
- **Delay above the timeout:** the file still arrives, but with many unnecessary retransmissions.

## Limitations

- The timeout is fixed rather than estimated from the round-trip time.
- The whole input file is read into memory.
- The receiver handles one transfer and then exits.

## TCP analysis

Measured by the group from a Wireshark capture of an HTTP POST upload to gaia.cs.umass.edu.

| Quantity | Value |
|---|---|
| Bytes transferred (HTTP request) | 149,276 |
| Transfer time | 0.472 s |
| Throughput | about 316 kB/s (2.5 Mbit/s) |
| Round-trip time | about 118 ms |
| Retransmissions in the connection | none |

The time-sequence graph shows bursts roughly one RTT apart, each larger than the last, which is consistent with TCP slow start.
