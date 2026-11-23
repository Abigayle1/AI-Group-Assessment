"""End-to-end checks using a temporary Prolog road database."""
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import integration
from integration import IntegrationError, PrologClient


SAMPLE_ROADS = """\
road(r1, a, b, 2, 20, paved, [], open, two_way).
road(r2, b, d, 2, 20, paved, [], open, two_way).
road(r3, a, c, 5, 3, unpaved, [deep_pothole], open, one_way).
road(r4, c, d, 5, 3, paved, [], open, two_way).
road(r5, a, d, 12, 15, paved, [], open, two_way).
road(r6, a, e, 1, 1, paved, [], open, one_way).
"""


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        source = Path(integration.BRIDGE).parent
        target = Path(self.temp.name)
        for filename in ("bridge.pl", "conditions.pl", "road_network.pl",
                         "route_finding.pl"):
            shutil.copy(source / filename, target / filename)
        (target / "road_data.pl").write_text(SAMPLE_ROADS, encoding="utf-8")
        self.bridge_patch = patch.object(integration, "BRIDGE", target / "bridge.pl")
        self.bridge_patch.start()
        self.client = PrologClient()

    def tearDown(self):
        self.bridge_patch.stop()
        self.temp.cleanup()

    def test_distance_time_and_avoidance(self):
        shortest = self.client.find_route("a", "d", "shortest")
        self.assertEqual(shortest["path"], ["a", "b", "d"])
        self.assertEqual((shortest["distance"], shortest["time"]), (4, 40))

        fastest = self.client.find_route("a", "d", "fastest")
        self.assertEqual(fastest["path"], ["a", "c", "d"])
        self.assertEqual((fastest["distance"], fastest["time"]), (10, 11))

        for option in ("avoid_unpaved", "avoid_deep_potholes"):
            with self.subTest(option=option):
                route = self.client.find_route("a", "d", "fastest", [option])
                self.assertEqual(route["path"], ["a", "d"])
                self.assertEqual(route["time"], 15)

    def test_one_way_no_route_and_admin_persistence(self):
        self.assertFalse(self.client.find_route("e", "a")["found"])
        road = dict(id="r7", source="e", destination="d", distance=1, time=1,
                    type="paved", conditions=[], status="open", direction="two_way")
        self.client.add_road(road)
        self.assertTrue(self.client.find_route("e", "d")["found"])
        self.assertIn("r7", {item["id"] for item in self.client.list_roads()})

        road["conditions"] = ["broken_cistern"]
        self.client.update_road(road)
        self.assertEqual(self.client.find_route("e", "d")["time"], 6)
        self.assertFalse(self.client.find_route(
            "e", "d", options=["avoid_broken_cisterns"])["found"])

        road["conditions"] = ["broken_cistern", "deep_pothole"]
        self.client.update_road(road)
        self.assertEqual(self.client.find_route("e", "d")["time"], 11)

        road["status"] = "closed"
        self.client.update_road(road)
        self.assertFalse(self.client.find_route("e", "d")["found"])
        self.client.remove_road("r7")
        self.assertNotIn("r7", {item["id"] for item in self.client.list_roads()})

    def test_invalid_update_does_not_remove_road(self):
        road = next(item for item in self.client.list_roads() if item["id"] == "r1")
        road["destination"] = road["source"]
        with self.assertRaises(ValueError):
            self.client.update_road(road)
        self.assertIn("r1", {item["id"] for item in self.client.list_roads()})
        with self.assertRaises(IntegrationError):
            self.client.remove_road("missing")

    def test_replace_roads_for_json_import(self):
        one_road = self.client.list_roads()[0]
        self.client.replace_roads([one_road])
        self.assertEqual(self.client.list_roads(), [one_road])
        self.assertFalse(self.client.find_route("a", "d")["found"])
        with self.assertRaises(ValueError):
            self.client.replace_roads([one_road, one_road])
        self.assertEqual(self.client.list_roads(), [one_road])


if __name__ == "__main__":
    unittest.main()
