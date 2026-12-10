"""Assign keys to the next clockwise marker on a consistent hash ring."""

from bisect import bisect_right
from hashlib import sha256
from typing import Iterable, Optional


HASH_SPACE = 1 << (sha256().digest_size * 8)


def hash_position(label: str) -> int:
    return int.from_bytes(sha256(label.encode("utf-8")).digest(), "big")


class HashRing:
    def __init__(self, virtual_nodes: int = 100) -> None:
        if virtual_nodes < 1:
            raise ValueError("virtual_nodes must be positive")
        self._virtual_nodes = virtual_nodes
        self._positions: list[int] = []
        self._owners: dict[int, str] = {}
        self._markers_by_node: dict[str, tuple[int, ...]] = {}

    def add_node(self, node: str, *, positions: Optional[Iterable[int]] = None) -> None:
        """Add a server using hashed markers or explicit positions for a small example."""
        if node in self._markers_by_node:
            raise ValueError(f"server already exists: {node}")
        if positions is None:
            positions = (
                hash_position(f"{node}:{index}") for index in range(self._virtual_nodes)
            )
        markers = tuple(positions)
        if not markers or any(not 0 <= marker < HASH_SPACE for marker in markers):
            raise ValueError("server must have at least one marker within the hash space")

        unique_markers = set(markers)
        if len(unique_markers) != len(markers) or unique_markers.intersection(self._owners):
            raise ValueError("marker positions must be unique")

        self._markers_by_node[node] = markers
        self._owners.update((marker, node) for marker in markers)
        self._positions = sorted(self._owners)

    def remove_node(self, node: str) -> None:
        """Remove every marker belonging to the server."""
        for marker in self._markers_by_node.pop(node):
            del self._owners[marker]
        self._positions = sorted(self._owners)

    def node_for_position(self, position: int) -> str:
        """Return the server at the first marker strictly clockwise from position."""
        if not 0 <= position < HASH_SPACE:
            raise ValueError("position must be within the hash space")
        if not self._positions:
            raise LookupError("cannot route a key on an empty hash ring")

        index = bisect_right(self._positions, position) % len(self._positions)
        return self._owners[self._positions[index]]

    def node_for(self, key: str) -> str:
        return self.node_for_position(hash_position(key))
