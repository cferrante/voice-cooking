"""The sockets one process holds whose far end is on another host (AC 8), read from /proc.

A process's sockets are the `socket:[inode]` links in /proc/PID/fd; the kernel's tables in
/proc/PID/net give each one's far end. TCP and UDP both count, so a DNS lookup shows. A socket
that only listens, or isn't connected, has no far end and is left out, as is any loopback one.
"""

import ipaddress
import os
from pathlib import Path

Connection = tuple[str, str, int, str]  # protocol, far address, far port, kernel state

_TABLES = {"tcp": "tcp", "tcp6": "tcp", "udp": "udp", "udp6": "udp"}


def _address(hex_address: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    raw = bytes.fromhex(hex_address)
    if len(raw) == 4:
        return ipaddress.IPv4Address(raw[::-1])
    # IPv6 is four 32-bit words, each in the host's (little-endian) order.
    words = b"".join(raw[i : i + 4][::-1] for i in range(0, 16, 4))
    v6 = ipaddress.IPv6Address(words)
    return v6.ipv4_mapped or v6


def _socket_inodes(pid: int) -> set[str]:
    inodes = set()
    for fd in Path(f"/proc/{pid}/fd").iterdir():
        try:
            target = os.readlink(fd)
        except OSError:  # closed while being read
            continue
        if target.startswith("socket:["):
            inodes.add(target[len("socket:[") : -1])
    return inodes


def outside_connections(pid: int) -> set[Connection]:
    inodes = _socket_inodes(pid)
    found: set[Connection] = set()
    for table, protocol in _TABLES.items():
        path = Path(f"/proc/{pid}/net/{table}")
        if not path.exists():
            continue
        for line in path.read_text().splitlines()[1:]:
            fields = line.split()
            far, state, inode = fields[2], fields[3], fields[9]
            if inode not in inodes:
                continue
            hex_address, hex_port = far.rsplit(":", 1)
            address, port = _address(hex_address), int(hex_port, 16)
            if address.is_unspecified or address.is_loopback:
                continue
            found.add((protocol, str(address), port, state))
    return found
