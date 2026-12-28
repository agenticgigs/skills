import unittest
from urllib.parse import urlparse, parse_qs

class TestJobbiGigsFiltering(unittest.TestCase):
    def test_rail_filtering_stripe(self):
        items = [
            {"_jobbi": {"reward": {"rail": "stripe"}}, "id": 1},
            {"_jobbi": {"reward": {"rail": "usdc-base"}}, "id": 2},
            {"_jobbi": {"reward": {"rail": "stripe"}}, "id": 3}
        ]
        rail = "stripe"
        filtered = [item for item in items if item.get('_jobbi', {}).get('reward', {}).get('rail') == rail]
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]['id'], 1)
        self.assertEqual(filtered[1]['id'], 3)

    def test_invalid_limit_edge_case(self):
        limit_str = "invalid"
        with self.assertRaises(ValueError):
            limit = int(limit_str)

if __name__ == '__main__':
    unittest.main()
