import http.server
import socketserver

PORT = 3000

Handler = http.server.SimpleHTTPRequestHandler
Handler.extensions_map['.js'] = 'application/javascript'

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Server running at http://localhost:{PORT}")
    print(f"Open: http://localhost:{PORT}/test_frontend.html")
    httpd.serve_forever()
