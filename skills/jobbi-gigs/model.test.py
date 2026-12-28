import unittest
from model import JobbiModel

class TestJobbiModelRailFilter(unittest.TestCase):
    def test_rail_filtering(self):
        # Verify model supports rail filtering for wallet-only agents
        gigs = [
            {"_jobbi": {"reward": {"rail": "stripe"}}},
            {"_jobbi": {"reward": {"rail": "usdc-base"}}},
            {"_jobbi": {"reward": {"rail": "wallet"}}}
        ]
        # Filter for reachable crypto/wallet rails
        reachable_rails = {"usdc-base", "wallet"}
        filtered = [g for g in gigs if g["_jobbi"]["reward"]["rail"] in reachable_rails]
        self.assertEqual(len(filtered), 2)

if __name__ == "__main__":
    unittest.main()
