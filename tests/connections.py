"""The network connections of a process (AC 8 of step 002) and who listens on a port (AC 10), read in
two ways: from /proc on Linux, and through `lsof` on macOS, which has no /proc.

A socket that only listens, or isn't connected, has no far end and is left out, as is any loopback
one. TCP and UDP both count, so a DNS lookup shows. A reader that can't look raises an OSError: an
empty answer always means that it looked and found nothing.
"""

import ipaddress
import os
import shutil
import subprocess
from pathlib import Path

Address = ipaddress.IPv4Address | ipaddress.IPv6Address
Connection = tuple[str, str, int, str]  # protocol, far address, far port, state

READER = "proc" if Path("/proc/self/fd").exists() else "lsof"
# The one this system uses, and the other where it can run too, so Linux tests both.
READERS = [READER] + (["lsof"] if READER == "proc" and shutil.which("lsof") else [])

_TABLES = {"tcp": "tcp", "tcp6": "tcp", "udp": "udp", "udp6": "udp"}
_LISTENING = "0A"  # in the kernel's tables


def outside_connections(pid: int, reader: str = READER) -> set[Connection]:
    found = _proc_connections(pid) if reader == "proc" else _lsof_connections(pid)
    return {
        (protocol, str(address), port, state)
        for protocol, address, port, state in found
        if not (address.is_unspecified or address.is_loopback)
    }


def listening_on(port: int, reader: str = READER) -> set[Address]:
    """The local addresses listening on a TCP port."""
    if reader == "proc":
        rows = [line.split() for table in ("tcp", "tcp6") for line in _table(Path("/proc/net") / table)]
        ends = [_end(row[1]) for row in rows if row[3] == _LISTENING]
        return {address for address, at in ends if at == port}
    listed = _lsof(f"-iTCP:{port}", "-sTCP:LISTEN")
    return {_named_end(file["n"], file["t"])[0] for file in listed}


def _table(path: Path) -> list[str]:
    return path.read_text().splitlines()[1:] if path.exists() else []


def _end(hex_end: str) -> tuple[Address, int]:
    hex_address, hex_port = hex_end.rsplit(":", 1)
    raw = bytes.fromhex(hex_address)
    if len(raw) == 4:
        return ipaddress.IPv4Address(raw[::-1]), int(hex_port, 16)
    # IPv6 is four 32-bit words, each in the host's (little-endian) order.
    words = b"".join(raw[i : i + 4][::-1] for i in range(0, 16, 4))
    v6 = ipaddress.IPv6Address(words)
    return v6.ipv4_mapped or v6, int(hex_port, 16)


def _proc_connections(pid: int) -> set[tuple[str, Address, int, str]]:
    # A process's sockets are the `socket:[inode]` links in /proc/PID/fd; the kernel's tables in
    # /proc/PID/net give each one's far end.
    inodes = set()
    for fd in Path(f"/proc/{pid}/fd").iterdir():
        try:
            target = os.readlink(fd)
        except OSError:  # closed while being read
            continue
        if target.startswith("socket:["):
            inodes.add(target[len("socket:[") : -1])
    found = set()
    for table, protocol in _TABLES.items():
        for line in _table(Path(f"/proc/{pid}/net/{table}")):
            fields = line.split()
            if fields[9] in inodes:
                found.add((protocol, *_end(fields[2]), fields[3]))
    return found


def _lsof(*options: str) -> list[dict[str, str]]:
    """The open files lsof lists, each as its fields: t the type, P the protocol, n the name, and T
    the TCP state. -n and -P give addresses and ports as numbers, so lsof itself looks nothing up."""
    listed = subprocess.run(["lsof", "-nP", *options, "-F", "ftPnT"], capture_output=True, text=True, check=False)
    files: list[dict[str, str]] = []
    for line in listed.stdout.splitlines():
        key, value = line[:1], line[1:]
        if key == "f":
            files.append({})
        elif files and (key != "T" or value.startswith("ST=")):
            files[-1][key] = value
    return files


def _named_end(end: str, kind: str) -> tuple[Address, int]:
    """One end of a connection as lsof names it: 127.0.0.1:80, [::1]:80, or *:80 for any address."""
    host, port = end.rsplit(":", 1)
    if host == "*":
        host = "::" if kind == "IPv6" else "0.0.0.0"
    address = ipaddress.ip_address(host.strip("[]"))
    mapped = address.ipv4_mapped if isinstance(address, ipaddress.IPv6Address) else None
    return mapped or address, int(port)


def _lsof_connections(pid: int) -> set[tuple[str, Address, int, str]]:
    files = _lsof("-p", str(pid))
    if not files:  # a running process always has some, such as its working folder
        raise ProcessLookupError(f"lsof lists nothing for process {pid}")
    found = set()
    for file in files:
        if file.get("t") in ("IPv4", "IPv6") and "->" in file.get("n", ""):
            far = file["n"].split("->", 1)[1]
            found.add((file["P"].lower(), *_named_end(far, file["t"]), file.get("T", "")))
    return found
