import socket
import threading
import os
import time

CACHE_DIR = "cache"
BACKENDS = ["localhost:8001", "localhost:8002"]
backend_index = 0
backend_lock = threading.Lock()


def get_next_backend():
    global backend_index
    with backend_lock:
        backend = BACKENDS[backend_index]
        backend_index = (backend_index + 1) % len(BACKENDS)
    return backend


def handle_client(client_socket):
    try:
        request = client_socket.recv(4096)
        if not request:
            client_socket.close()
            return

        request_line = request.split(b"\r\n")[0].decode()
        filename = request_line.split()[1].strip("/")
        if not filename:
            filename = "index.html"

        cache_path = os.path.join(CACHE_DIR, f"{filename}.cache")

        if os.path.exists(cache_path):
            print("Cache Hit")
            with open(cache_path, 'rb') as f:
                cached_response = f.read()
            client_socket.sendall(cached_response)
            client_socket.close()
            return

        print("Cache Miss")

        backend = None
        sticky_cookie = None
        for line in request.decode().split("\r\n"):
            if line.lower().startswith("cookie:"):
                parts = line.split(":", 1)[1].split(";")
                for part in parts:
                    if "sticky_backend=" in part:
                        sticky_cookie = part.strip().split("=")[1]

        if sticky_cookie in BACKENDS:
            backend = sticky_cookie
            print(f"Sticky session: using backend {backend}")
        else:
            backend = get_next_backend()
            print(f"Round robin: using backend {backend}")

        host, port = backend.split(":")
        backend_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        backend_socket.settimeout(3)
        try:
            backend_socket.connect((host, int(port)))
        except ConnectionRefusedError:
            print("502 Bad Gateway")
            client_socket.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n<h1>502 Bad Gateway</h1>")
            client_socket.close()
            return
        except socket.timeout:
            print("504 Gateway Timeout")
            client_socket.sendall(b"HTTP/1.1 504 Gateway Timeout\r\n\r\n<h1>504 Gateway Timeout</h1>")
            client_socket.close()
            return

        backend_socket.sendall(request)
        response = b""
        while True:
            data = backend_socket.recv(4096)
            if not data:
                break
            response += data
        backend_socket.close()

        if b"200 OK" in response:
            os.makedirs(CACHE_DIR, exist_ok=True)
            with open(cache_path, 'wb') as f:
                f.write(response)
            print("Response cached")

        if sticky_cookie not in BACKENDS:
            header_end = response.find(b"\r\n\r\n")
            if header_end != -1:
                set_cookie_header = f"\r\nSet-Cookie: sticky_backend={backend}; Path=/".encode()
                response = response[:header_end] + set_cookie_header + response[header_end:]
                print(f"Set-Cookie header added for backend {backend}")

        client_socket.sendall(response)

    except Exception as e:
        print("Unhandled error:", e)
    finally:
        client_socket.close()


def start_proxy_server(host='0.0.0.0', port=8080):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"[*] Load Balancer listening on {host}:{port}")

    while True:
        client_socket, addr = server_socket.accept()
        print(f"[*] Accepted connection from {addr}")
        client_thread = threading.Thread(target=handle_client, args=(client_socket,))
        client_thread.start()


if __name__ == '__main__':
    start_proxy_server()
