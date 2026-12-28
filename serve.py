import http.server
import socketserver
import os

PORT = 3000
os.chdir(os.path.dirname(os.path.abspath(__file__)))

class handler(http.server.SimpleHTTPRequestHandler):
    # Vercel's cleanUrls, locally: /about serves about.html.
    def translate_path(self, path):
        p = super().translate_path(path)
        return p + '.html' if not os.path.exists(p) and os.path.isfile(p + '.html') else p


handler.extensions_map.update({'.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript'})

with socketserver.TCPServer(("", PORT), handler) as httpd:
    print(f"Serving at http://localhost:{PORT}")
    httpd.serve_forever()
