from dataclasses import dataclass
from pathlib import Path
import json
import re
import socket


MAC_PATTERN = re.compile(r"^([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}$|^[0-9a-fA-F]{12}$")


@dataclass(frozen=True)
class WolMachine:
    name: str
    mac_address: str
    broadcast_address: str
    port: int
    enabled: bool
    allowed_discord_user_ids: set[int]


def load_machines(config_file: Path) -> dict[str, WolMachine]:
    with config_file.open("r", encoding="utf-8") as file:
        data = json.load(file)

    machines: dict[str, WolMachine] = {}
    for raw_machine in data.get("machines", []):
        machine = WolMachine(
            name=str(raw_machine.get("name", "")).strip(),
            mac_address=str(raw_machine.get("mac_address", "")).strip(),
            broadcast_address=str(raw_machine.get("broadcast_address", "255.255.255.255")).strip(),
            port=int(raw_machine.get("port", 9)),
            enabled=bool(raw_machine.get("enabled", False)),
            allowed_discord_user_ids={int(item) for item in raw_machine.get("allowed_discord_user_ids", [])},
        )
        if machine.name:
            machines[machine.name.lower()] = machine

    return machines


def normalize_mac_address(mac_address: str) -> str:
    compact = mac_address.replace(":", "").replace("-", "").strip()
    if not MAC_PATTERN.match(mac_address) or len(compact) != 12:
        raise ValueError("invalid MAC address")
    return compact


def build_magic_packet(mac_address: str) -> bytes:
    compact_mac = normalize_mac_address(mac_address)
    mac_bytes = bytes.fromhex(compact_mac)
    return b"\xff" * 6 + mac_bytes * 16


def send_magic_packet(machine: WolMachine) -> None:
    packet = build_magic_packet(machine.mac_address)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(packet, (machine.broadcast_address, machine.port))
