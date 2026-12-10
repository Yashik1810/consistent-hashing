# Consistent hashing

A small Python implementation of a consistent hash ring for routing cache keys. It simulates adding a fifth cache server and measures how many keys change owners and how evenly the servers share the keys.

## Run it locally

You need Git to clone the repository and Python 3.9 or newer to run it. The code uses the Python standard library, so running it requires no package installation. The demo computes assignments in memory using server names such as `cache-a`. It does not start cache servers.

**macOS or Linux**

```bash
git clone https://github.com/Yashik1810/consistent-hashing.git
cd consistent-hashing
python3 --version
python3 -m unittest -v
python3 demo.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/Yashik1810/consistent-hashing.git
cd consistent-hashing
py -3 --version
py -3 -m unittest -v
py -3 demo.py
```

The test command runs eight tests for routing, wraparound, and changes to server membership.

## How the hash ring works

[`hash_ring.py`](hash_ring.py) uses SHA-256 to turn each key and each server marker into a stable integer position. A server can own multiple markers, called **virtual nodes**. For example, the markers for `cache-a` are hashed from labels such as `cache-a:0` and `cache-a:1`. Both markers route keys to the same server.

1. **Look up a key.** `node_for(key)` hashes the key and searches the sorted marker positions with `bisect_right`. It picks the first marker strictly clockwise from the key. If the search reaches the end, it wraps to the first marker. A key exactly on a marker advances to the next one.
2. **Add a server.** `add_node()` inserts the server's markers while retaining the positions of existing markers. Only keys that encounter a new marker first change owners.
3. **Remove a server.** `remove_node()` deletes all that server's markers. Each affected stretch goes to the next surviving marker clockwise, so one departure can send keys to several servers.

To trace the routing rule by hand, use explicit marker positions.

```python
from hash_ring import HashRing

ring = HashRing()
ring.add_node("A", positions=[20])
ring.add_node("B", positions=[70])

print(ring.node_for_position(35))  # B
print(ring.node_for_position(90))  # A, after wrapping

ring.add_node("C", positions=[50])
print(ring.node_for_position(35))  # C
print(ring.node_for_position(60))  # B
```

## What the demo measured

[`demo.py`](demo.py) assigns the same 10,000 keys to four servers, adds `cache-e`, and compares each key's owner before and after. It repeats the experiment with one marker per server and with 100. After the join, an even split would give each of the five servers 2,000 keys.

| Markers per server | Keys reassigned | Moves between existing servers | Fewest to most keys per server |
| --- | ---: | ---: | ---: |
| 1 | 807 (8.1%) | 0 | 202–4,759 |
| 100 | 2,233 (22.3%) | 0 | 1,885–2,233 |

“Keys reassigned” counts keys whose lookup picked a different server after the join. In both runs, every reassigned key went to `cache-e`. With one marker, `cache-e` picked up only 807 keys and the busiest server still held 4,759. With 100 markers, the joining server picked up 2,233 and all five servers ended up close to the even share. The extra markers spread each server's ownership across smaller stretches of the ring.
