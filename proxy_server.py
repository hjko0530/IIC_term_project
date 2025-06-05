import socket
# Set the server IP address and port
# TODO Start
HOST, PORT = "127.0.0.1", 9999
# TODO end

# Create a server socket, bind it to the specified IP and port, and start listening
# TODO Start
proxySocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
proxySocket.bind((HOST, PORT))
proxySocket.listen()
# TODO end

while True:
    print('[Proxy] Ready to serve...')
    # Accept an incoming connection and get the client's address
    # TODO Start
    client_socket, client_address = proxySocket.accept()
    # TODO end

    print('[Proxy] Received a connection from:', client_address)

    try:
        # Receive and parse the client's request
        # TODO Start
        request = client_socket.recv(2048).decode()
        # TODO end
        print(f"[Proxy] client request: {request}")       

        # Extract the requested filename from the HTTP request
        if request == "":
            request = "/ /"
        filename = request.split()[1].partition("/")[2]
        print(f"[Proxy] {filename}")
        if filename == "favicon.ico":
            continue
        file_path = "/" + filename
        print(f"[Proxy] {file_path}")
        # Check if the requested file is available in the cache
        file_exist = "false"
        try:
            output_data = " "
            with open(file_path[1:], "r") as cache_file:
                output_data = cache_file.readlines()
            file_exist = "true"

            # ProxyServer finds a cache hit and generates a response message
            # Send the file data to the client
            # TODO Start
            re_header = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n"
            client_socket.sendall(re_header.encode('utf-8'))
            for line in output_data:
                client_socket.sendall(line.encode())
            print('[Proxy] Read from cache')
            # TODO End



        # If the file is not found in the cache, forward the request to the web server
        except FileNotFoundError:
            if file_exist == "false":
                # # Establish a connection to the web server
                WEB_HOST, WEB_PORT = "127.0.0.1", 2094
                # TODO Start
                web_server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                # TODO End

                try:
                    print("[WEB] Trying to connect to the web server")
                    # Connect the socket to the web server port
                    # TODO Start
                    web_server_socket.connect((WEB_HOST, WEB_PORT)) 
                    print("[WEB] Connected successfully")
                    file_obj = web_server_socket.makefile('rw', None)

                    request_line = f"GET {file_path} HTTP/1.1\r\n"
                    print(f"[WEB] {request_line}")  
                    # Replace with actual host
                    file_obj.write(request_line)
                    file_obj.flush()
                    print("[WEB] Sent the request to the web server successfully")
                    # TODO End


                    response = file_obj.readline()
                    state = response.split()[1]
                    print("[WEB] state: " + state) 
                    print(f"[WEB] response {response}")
                    if state == "404":
                        client_socket.send(response.encode())
                    else:
                        response = file_obj.readlines()
                        # Cache only valid files and send the valid response to the client
                        with open(f".{file_path}", "w") as cache_file:
                            for line in response[3:]:
                                cache_file.write(line)
                        print("Wrote the file to the cache successfully")
                        # TODO End
                        client_socket.send("HTTP/1.1 200 OK\r\n".encode('utf-8'))
                        client_socket.send("Content-Type:text/html\r\n\r\n".encode('utf-8'))
                        for line in response[3:]:
                            client_socket.send(line.encode())
                        # TODO
                        print("[WEB] Sent the data from the web server to the client")
                        file_obj.close()
                except Exception as e:
                # Handle errors related to connection issues or invalid requests
                    print("Illegal request:", e)
                    file_obj.close()

    finally:
        # Ensure the connection to the web server is closed properly
        # TODO Start
        client_socket.close()
        # TODO End

        # Close the client socket
serverSocket.close()        