import unittest
import json
import sys
import os

# Ensure src is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from server import app

class TestJobbiGigsRailFilterIntegration(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_filter_by_rail_valid(self):
        response = self.app.get('/gigs.json?rail=usdc-base')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('items', data)
        for item in data['items']:
            rail = item.get('_jobbi', {}).get('reward', {}).get('rail')
            self.assertEqual(rail, 'usdc-base')

    def test_filter_by_multiple_rails(self):
        response = self.app.get('/gigs.json?rail=usdc-base,wallet')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('items', data)
        for item in data['items']:
            rail = item.get('_jobbi', {}).get('reward', {}).get('rail')
            self.assertIn(rail, ['usdc-base', 'wallet'])

    def test_filter_by_rail_case_insensitive(self):
        response = self.app.get('/gigs.json?rail=Stripe')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('items', data)
        for item in data['items']:
            rail = item.get('_jobbi', {}).get('reward', {}).get('rail')
            self.assertEqual(rail, 'stripe')

    def test_filter_by_nonexistent_rail(self):
        response = self.app.get('/gigs.json?rail=quantum-credit')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data.get('items', [])), 0)

    def test_filter_missing_rail_param(self):
        response = self.app.get('/gigs.json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertGreater(len(data.get('items', [])), 0)

if __name__ == '__main__':
    unittest.main()
