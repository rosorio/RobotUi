import socket
import os

# -------------------------
# Serve static file
# -------------------------
def serve_file(basedir, filename):

    byte = bytearray()
    # remove leading "/"
    if filename.startswith("/"):
        filename = filename[1:]

    # Default index file
    if filename == "":
        filename = "index.html"

    full_filename = basedir + filename

    try:
        stat = os.stat(full_filename)  # test if file exists

        content_type = get_content_type(full_filename)

        header = """HTTP/1.1 200 OK\r
Content-Type: {}\r
Content-Length: {}\r
\r
""".format(content_type, stat[6])

        byte = header.encode()

        # Stream file in chunks (important for memory!)
        with open(full_filename, "rb") as f:
            while True:
                chunk = f.read(512)
                if not chunk:
                    break
                byte += chunk
        return byte

    except OSError:
        return default_404().encode()

# -------------------------
# Content-Type detection
# -------------------------
def get_content_type(filename):
    if filename.endswith(".html"):
        return "text/html"
    elif filename.endswith(".css"):
        return "text/css"
    elif filename.endswith(".js"):
        return "application/javascript"
    elif filename.endswith(".json"):
        return "application/json"
    elif filename.endswith(".png"):
        return "image/png"
    elif filename.endswith(".jpg") or filename.endswith(".jpeg"):
        return "image/jpeg"
    else:
        return "text/plain"

# -------------------------
# Default 404
# -------------------------
def default_404():
    return """HTTP/1.1 404 Not Found\r
Content-Type: text/html\r
\r
<html>
<head><title>404</title></head>
<body><h1>404 - Page Not Found</h1></body>
</html>
"""

class MicroWebServer:

    def __init__(self):
        self.routes = {}

    # -------------------------
    # Router method
    # -------------------------
    def add_route(self, path, method, handler):
        method = method.upper()

        if path not in self.routes:
            self.routes[path] = {}

        self.routes[path][method] = handler

    # -------------------------
    # Extract Post Data
    # -------------------------
    def extract_post_data(self, request):
    # request is a bytes object from socket.recv()
        try:
            header_end = request.find("\r\n\r\n")
            if header_end == -1:
                print("No body found")
                return None  # No body found

            body = request[header_end + 4:]  # Skip the separator
            return body
        except:
            return None

    # -------------------------
    # Start server
    # -------------------------
    def start(self, port):
        addr = socket.getaddrinfo("0.0.0.0", port)[0][-1]
        server_socket = socket.socket()
        server_socket.bind(addr)
        server_socket.listen(5)

        print("Server listening on port", port)

        while True:
            client, client_addr = server_socket.accept()

            try:
                request = client.recv(1024).decode()

                if not request:
                    client.close()
                    continue

                request_line = request.split("\r\n")[0]
                parts = request_line.split()

                if len(parts) != 3:
                    client.send(default_404().encode())
                    client.close()
                    continue

                method, full_path, _ = parts

                path, query_params = self.parse_path(full_path)

                post_data = ""
                if method == "POST":
                    post_data = self.extract_post_data(request)
                self.handle_request(client, path, method, query_params, post_data)

            except Exception as e:
                print("Error:", e)
                try:
                    client.send(default_404().encode())
                except:
                    pass

            finally:
                try:
                    client.close()
                except:
                    pass

    # -------------------------
    # Parse path + query
    # -------------------------
    def parse_path(self, full_path):
        if "?" in full_path:
            path, query_string = full_path.split("?", 1)
            query_params = self.parse_query(query_string)
        else:
            path = full_path
            query_params = {}

        return path, query_params

    def parse_query(self, query_string):
        params = {}
        pairs = query_string.split("&")

        for pair in pairs:
            if "=" in pair:
                key, value = pair.split("=", 1)
                params[key] = value
            else:
                params[pair] = ""

        return params

    # -------------------------
    # Handle request
    # -------------------------
    def handle_request(self, client, path, method, query_params, post_data):
        method = method.upper()

        if path in self.routes and method in self.routes[path]:
            response = self.routes[path][method](query_params, post_data)

            # If handler returns string, send it
            if isinstance(response, str):
                client.send(response.encode())
            elif isinstance(response, bytes):
                client.send(response)
                
            return

        # If not found in routes → try serving static file
        client.send(serve_file("/static/", path))


