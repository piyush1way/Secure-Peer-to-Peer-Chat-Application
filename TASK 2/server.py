import socket
import threading

class ChatServer:
    def __init__(self, host="127.0.0.1", port=11119):

        # Creating  socket 
        self.main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Socket to reuse the same address
        self.main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # Binding the socket 
        self.main_socket.bind((host, port))

        # listining up to 5 connections
        self.main_socket.listen(5)

        # Dict to store details of connected users:
        self.connected_users = {} 

        #  lock to update data across threads.
        self.lock = threading.Lock()
        print(f"[SERVER] Started on {host}:{port}")

    # function to handle the clients simultaneously
    def handle_client(self, client_conn, client_addr):
        try:
            # receiving data from client
            data_received = client_conn.recv(1024).decode().split()
            if len(data_received) != 2:
                return
            # extracting username and P2P port from client
            username, p2p_listen_port = data_received[0], int(data_received[1])
            
            # adding lock
            with self.lock:
                self.connected_users[username] = (client_addr[0], p2p_listen_port, client_conn)
            print(f"[SERVER] User {username} connected from {client_addr[0]}:{p2p_listen_port}")

            # processing the requests from clients untill they terminate
            while True:
                try:
                    request = client_conn.recv(1024).decode()
                    if not request:
                        break

                    if request == "LIST":
                        # Send a list of connected users to  client.
                        with self.lock:
                            user_list_str = "\n".join(
                                f"{user} {info[0]} {info[1]}"
                                for user, info in self.connected_users.items()
                            )
                        client_conn.send(user_list_str.encode())
                    elif request == "EXIT":
                        # Received EXIT break the loop.
                        break
                except:
                    break

        finally:
            # When the client disconnects removeing dict of client 
            with self.lock:
                disconnected_user = None
                for user_name, (_, _, conn_sock) in self.connected_users.items():
                    if conn_sock == client_conn:
                        disconnected_user = user_name
                        break
                if disconnected_user:
                    del self.connected_users[disconnected_user]
                    print(f"[SERVER] User {disconnected_user} disconnected")
            client_conn.close()

    def start(self):
        print("[SERVER] Waiting for connections...")
        try:
            # wait for new client connections.
            while True:
                client_conn, client_addr = self.main_socket.accept()
                # For new connection assigning new thread to handle that client
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_conn, client_addr)
                )
                client_thread.start()
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")
        finally:
            # Close all client sockets when server terminate
            with self.lock:
                for _, (_, _, conn_sock) in self.connected_users.items():
                    conn_sock.close()
            self.main_socket.close()

if __name__ == "__main__":
    server = ChatServer()
    server.start()

