# Serves bin/site on port 8123 for a local look.
import http.server,os,socketserver
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bin/site')); http.server.SimpleHTTPRequestHandler.extensions_map.update({'.wasm':'application/wasm','.js':'text/javascript','.webp':'image/webp'})
class S(socketserver.ThreadingTCPServer): allow_reuse_address=True; daemon_threads=True
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S(('127.0.0.1',8123),http.server.SimpleHTTPRequestHandler).serve_forever()
