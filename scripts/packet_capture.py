
from scapy.all import sniff, IP, IPv6, TCP, UDP
from collections import defaultdict
from datetime import datetime
import socket

DOMAIN = "mail.google.com"

GMAIL_IPS = {
    result[4][0]
    for result in socket.getaddrinfo(DOMAIN, 443)
}

capture_filter = (
    "(" + " or ".join(f"host {ip}" for ip in GMAIL_IPS) + ")"
    " and (tcp port 443 or udp port 443)"
)

flows = defaultdict(lambda: {
    "first_seen": None,
    "last_seen": None,
    "packets": 0,
    "bytes": 0,
    "sent_packets": 0,
    "received_packets": 0,
    "sent_bytes": 0,
    "received_bytes": 0
})

def process_packet(packet):
    if IP in packet:
        src, dst = packet[IP].src, packet[IP].dst
    elif IPv6 in packet:
        src, dst = packet[IPv6].src, packet[IPv6].dst
    else:
        return

    if TCP in packet:
        proto = "TCP"
        sport, dport = packet[TCP].sport, packet[TCP].dport
    elif UDP in packet:
        proto = "UDP"
        sport, dport = packet[UDP].sport, packet[UDP].dport
    else:
        return

    # Canonical flow key: same key for both directions
    if (src, sport) < (dst, dport):
        key = (src, sport, dst, dport, proto)
        direction = "forward"
    else:
        key = (dst, dport, src, sport, proto)
        direction = "reverse"

    flow = flows[key]

    now = datetime.now()
    size = len(packet)

    if flow["first_seen"] is None:
        flow["first_seen"] = now

    flow["last_seen"] = now
    flow["packets"] += 1
    flow["bytes"] += size

    if direction == "forward":
        flow["sent_packets"] += 1
        flow["sent_bytes"] += size
    else:
        flow["received_packets"] += 1
        flow["received_bytes"] += size

    print(
        f"[FLOW] {src}:{sport} -> {dst}:{dport} "
        f"| {proto} | {size} bytes"
    )

def show_summary():
    print("\n========== FLOW SUMMARY ==========")

    for key, flow in flows.items():
        src, sport, dst, dport, proto = key

        print(f"\n{src}:{sport} <-> {dst}:{dport}")
        print("Protocol:", proto)
        print("First seen:", flow["first_seen"])
        print("Last seen:", flow["last_seen"])
        print("Total packets:", flow["packets"])
        print("Total bytes:", flow["bytes"])
        print("Sent packets:", flow["sent_packets"])
        print("Received packets:", flow["received_packets"])
        print("Sent bytes:", flow["sent_bytes"])
        print("Received bytes:", flow["received_bytes"])

print("[+] Monitoring Gmail flows...")

try:
    sniff(
        filter=capture_filter,
        prn=process_packet,
        store=False
    )
except KeyboardInterrupt:
    show_summary()
