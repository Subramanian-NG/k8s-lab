import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


APP_NAME = os.getenv("APP_NAME", "k8s-lab-api")
APP_VERSION = os.getenv("APP_VERSION", "v1")
READY = os.getenv("READY", "true").lower() == "true"
SECRET_MESSAGE = os.getenv("SECRET_MESSAGE", "not-set")
PORT = int(os.getenv("PORT", "8080"))

counter = 0


def response(handler, status, payload):
    body = json.dumps(payload, indent=2).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global counter

        if self.path == "/":
            response(self, 200, {
                "app": APP_NAME,
                "version": APP_VERSION,
                "message": "Hello from a containerized API",
            })
            return

        if self.path == "/health":
            response(self, 200, {"status": "alive"})
            return

        if self.path == "/ready":
            if READY:
                response(self, 200, {"status": "ready"})
            else:
                response(self, 503, {"status": "not-ready"})
            return

        if self.path == "/count":
            counter += 1
            response(self, 200, {"count": counter})
            return

        if self.path == "/secret":
            response(self, 200, {"secretMessage": SECRET_MESSAGE})
            return

        response(self, 404, {"error": "not found"})

    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args), flush=True)


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"{APP_NAME} {APP_VERSION} listening on {PORT}", flush=True)
    server.serve_forever()
