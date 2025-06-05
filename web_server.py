import socket
import threading
import os
import sys

HTML_DIR = "./"
HOST = "localhost"

def handle_client(client_socket, addr):
    try:
        request = client_socket.recv(1024).decode()
        request_line = request.splitlines()[0]
        print(f"[{addr}] {request_line}")
        method, path, _ = request_line.split()
        filename = path.strip("/") or "index.html"
        filepath = os.path.join(HTML_DIR, filename)

        if os.path.exists(filepath):
            with open(filepath, "rb") as f:
                body = f.read()
            header = "HTTP/1.1 200 OK\r\nContent-Length: {}\r\n\r\n".format(len(body))
            client_socket.sendall(header.encode() + body)
        else:
            response = "HTTP/1.1 404 Not Found\r\n\r\n<h1>404 Not Found</h1>"
            client_socket.sendall(response.encode())
    except Exception as e:
        print(f"[{addr}] Error:", e)
    finally:
        client_socket.close()

def start_server(port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, port))
    server_socket.listen(5)
    print(f"[+] Web server running at http://{HOST}:{port}")

    while True:
        client_socket, addr = server_socket.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket, addr))
        thread.start()

if __name__ == "__main__":
    if len(sys.argv) == 2:
        start_server(int(sys.argv[1]))
    else:
        t1 = threading.Thread(target=start_server, args=(8001,))
        t2 = threading.Thread(target=start_server, args=(8002,))
        t1.start()
        t2.start()
        t1.join()
        t2.join()
