import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('jobbi-gigs')

class JobbiGigsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path not in ('/gigs.json', '/mcp'):
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error": "Not Found"}')
            return

        query_params = parse_qs(parsed_path.query)
        lane = query_params.get('lane', [None])[0]
        rail = query_params.get('rail', [None])[0]
        limit_str = query_params.get('limit', ['100'])[0]

        try:
            limit = int(limit_str)
            if limit < 1 or limit > 1000:
                raise ValueError()
        except ValueError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'{"error": "Invalid limit parameter. Must be between 1 and 1000."}')
            return

        # Mock dataset representing the 599-row snapshot feed
        items = [
            {"_jobbi": {"source": "algora", "reward": {"rail": "stripe"}}, "title" : "Algora Gig 1"},
            {"_jobbi": {"source": "agentbounties", "reward": {"rail": "usdc-base"}}, "title": "Base Gig 1"},
            {"_jobbi": {"source": "issuehunt", "reward": {"rail": "stripe"}}, "title" : "IssueHunt Gig 1"}
        ]

        filtered_items = items
        if rail:
            filtered_items = [
                item for item in filtered_items 
                if item.get('_jobbi', {}).get('reward', {}).get('rail') == rail
            ]

        response_data = {
            "lane": lane,
            "rail": rail,
            "count": len(filtered_items[:limit]),
            "items": filtered_items[:limit]
        }

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response_data).encode('utf-8'))

def run(server_class=HTTPServer, handler_class=JobbiGigsHandler, port=8080):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    logger.info(f'Starting server on port {port}...')
    httpd.serve_forever()

if __name__ == '__main__':
    run()
