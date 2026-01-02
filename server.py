#!/usr/bin/env python3
"""
Simple proxy server that serves static files and proxies article fetches to bypass CORS.
"""

import http.server
import urllib.request
import urllib.error
from urllib.parse import urlparse, parse_qs
import ssl
import signal

PORT = 8000

# Ignore broken pipe errors (client disconnected)
signal.signal(signal.SIGPIPE, signal.SIG_DFL)

class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        # Ignore favicon requests
        if parsed.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return

        # Handle proxy requests for article content
        if parsed.path == '/proxy':
            self.handle_proxy()
        else:
            # Serve static files normally
            super().do_GET()

    def handle_proxy(self):
        """Fetch external URL and return content, bypassing CORS."""
        url = ""
        try:
            # Parse the URL from query string
            query = parse_qs(urlparse(self.path).query)
            url = query.get('url', [''])[0]

            if not url:
                self.send_error(400, 'Missing url parameter')
                return

            print(f"[proxy] {url[:70]}...")

            # Create SSL context that doesn't verify (some sites have cert issues)
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE

            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            })

            with urllib.request.urlopen(req, timeout=10, context=ctx) as response:
                content = response.read()

                # Try to decode as text, limit to 50KB
                try:
                    text = content[:50000].decode('utf-8', errors='ignore')
                except:
                    text = content[:50000].decode('latin-1', errors='ignore')

                # Send response
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(text.encode('utf-8'))

        except BrokenPipeError:
            # Client disconnected, ignore
            pass
        except urllib.error.HTTPError as e:
            print(f"[proxy] HTTP {e.code}: {url[:50]}")
            try:
                self.send_response(e.code)
                self.end_headers()
            except BrokenPipeError:
                pass
        except urllib.error.URLError as e:
            print(f"[proxy] Error: {e.reason}")
            try:
                self.send_response(502)
                self.end_headers()
            except BrokenPipeError:
                pass
        except Exception as e:
            print(f"[proxy] Error: {e}")
            try:
                self.send_response(500)
                self.end_headers()
            except BrokenPipeError:
                pass


if __name__ == '__main__':
    print(f"Starting server at http://localhost:{PORT}")
    print("Press Ctrl+C to stop")
    with http.server.HTTPServer(('', PORT), ProxyHandler) as httpd:
        httpd.serve_forever()
