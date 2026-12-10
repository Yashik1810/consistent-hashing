import unittest

from hash_ring import HashRing


class HashRingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ring = HashRing()
        self.ring.add_node("A", positions=[20])
        self.ring.add_node("B", positions=[70])

    def test_routes_clockwise_and_wraps_at_the_end(self) -> None:
        for position, expected in [(10, "A"), (35, "B"), (60, "B"), (90, "A")]:
            with self.subTest(position=position):
                self.assertEqual(self.ring.node_for_position(position), expected)

    def test_a_key_exactly_on_a_marker_goes_to_the_next_marker(self) -> None:
        self.assertEqual(self.ring.node_for_position(20), "B")
        self.assertEqual(self.ring.node_for_position(70), "A")

    def test_empty_ring_cannot_route_a_key(self) -> None:
        with self.assertRaises(LookupError):
            HashRing().node_for("user:42")

    def test_adding_then_removing_a_marker_restores_the_original_assignments(self) -> None:
        before = [self.ring.node_for_position(position) for position in range(100)]
        self.ring.add_node("C", positions=[50])
        after = [self.ring.node_for_position(position) for position in range(100)]
        self.assertEqual(
            [position for position in range(100) if before[position] != after[position]],
            list(range(20, 50)),
        )
        self.assertEqual(after[20:50], ["C"] * 30)
        self.ring.remove_node("C")
        self.assertEqual(
            [self.ring.node_for_position(position) for position in range(100)], before
        )

    def test_adding_a_server_only_reassigns_keys_to_that_server(self) -> None:
        ring = HashRing(virtual_nodes=100)
        for node in ("A", "B", "C", "D"):
            ring.add_node(node)
        keys = [f"user:{number}" for number in range(1000)]
        before = {key: ring.node_for(key) for key in keys}
        ring.add_node("E")
        after = {key: ring.node_for(key) for key in keys}
        moved_to = {after[key] for key in keys if before[key] != after[key]}
        self.assertEqual(moved_to, {"E"})

    def test_removing_a_server_redistributes_only_its_keys(self) -> None:
        self.ring.add_node("C", positions=[10, 50])
        before = [self.ring.node_for_position(position) for position in range(100)]
        self.ring.remove_node("C")
        after = [self.ring.node_for_position(position) for position in range(100)]
        moves = {(old, new) for old, new in zip(before, after) if old != new}
        self.assertEqual(moves, {("C", "A"), ("C", "B")})

    def test_assignment_is_independent_of_server_addition_order(self) -> None:
        forward, reverse = HashRing(), HashRing()
        servers = ("A", "B", "C")
        for node in servers:
            forward.add_node(node)
        for node in reversed(servers):
            reverse.add_node(node)
        for number in range(100):
            key = f"user:{number}"
            self.assertEqual(forward.node_for(key), reverse.node_for(key))

    def test_rejected_addition_leaves_the_ring_usable(self) -> None:
        with self.assertRaisesRegex(ValueError, "positions must be unique"):
            self.ring.add_node("C", positions=[50, 70])
        self.assertEqual(self.ring.node_for_position(35), "B")
        self.ring.add_node("C", positions=[50])
        self.assertEqual(self.ring.node_for_position(35), "C")


if __name__ == "__main__":
    unittest.main()
