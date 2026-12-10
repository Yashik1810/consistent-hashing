"""Measure what happens to 10,000 cache keys when a fifth server joins."""

from collections import Counter

from hash_ring import HashRing


def main() -> None:
    keys = [f"user:{number}" for number in range(10_000)]
    servers = ["cache-a", "cache-b", "cache-c", "cache-d", "cache-e"]
    joining = servers[-1]
    even_share = len(keys) // len(servers)

    print(f"{len(keys):,} keys, four cache servers, then {joining} joins")
    print(f"An even split after the join would give each server {even_share:,} keys.")

    for virtual_nodes in (1, 100):
        ring = HashRing(virtual_nodes)
        for server in servers[:-1]:
            ring.add_node(server)

        before = {key: ring.node_for(key) for key in keys}
        ring.add_node(joining)
        after = {key: ring.node_for(key) for key in keys}
        moved = [key for key in keys if before[key] != after[key]]
        moved_between_existing = sum(after[key] != joining for key in moved)
        counts = Counter(after.values())
        fewest = min(counts[server] for server in servers)
        most = max(counts[server] for server in servers)

        print(f"\n{virtual_nodes} marker(s) per server")
        print(f"  Keys reassigned: {len(moved):,} ({len(moved) / len(keys):.1%})")
        print(f"  Keys moved between existing servers: {moved_between_existing:,}")
        print(f"  Keys per server after the join: {fewest:,} to {most:,}")


if __name__ == "__main__":
    main()
