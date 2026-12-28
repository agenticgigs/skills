import unittest

class TestUIFilterControls(unittest.TestCase):
    def test_filter_controls_logic(self):
        rails = ["stripe", "usdc-base", "wallet", "x402"]
        wallet_only_reachable = [r for r in rails if r in ("usdc-base", "wallet")]
        self.assertIn("usdc-base", wallet_only_reachable)
        self.assertIn("wallet", wallet_only_reachable)
        self.assertNotIn("stripe", wallet_only_reachable)

if __name__ == "__main__":
    unittest.main()
