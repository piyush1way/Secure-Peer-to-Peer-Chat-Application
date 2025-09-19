import socket
import threading

# Dict to store connected users
connected_users = {}

def process_client(conn, addr):
    try:
        # Receiveing user name and port from client
        data_received = conn.recv(1024).decode().strip()
        parts = data_received.split()
        if len(parts) < 2:
            conn.close()
            return
        user_name, client_port = parts[0], int(parts[1])
        if user_name in connected_users:
            conn.send(b"Username already taken")
            conn.close()
            return
        # storing the user ip address and port.
        connected_users[user_name] = (addr[0], client_port)
        print(f"[SERVER] {user_name} connected from {addr[0]}:{client_port}")

        # Handle incoming requests from the client.
        while True:
            request = conn.recv(1024).decode().strip()
            if not request:
                break
            if request == "LIST":
                # Send the list of connected users to client
                user_list = ""
                for user, (ip, port) in connected_users.items():
                    user_list += f"{user} {ip} {port}\n"
                conn.send(user_list.encode())
            elif request == "EXIT":
                break
    except Exception as err:
        print(f"[ERROR] {err}")
    finally:
        if 'user_name' in locals():
            print(f"[SERVER] {user_name} disconnected")
            connected_users.pop(user_name, None)
        conn.close()

def start_server():
    # Creating the server socket.
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # binding the ip and port
    server_sock.bind(("0.0.0.0", 11119))
    # 5 users can connect to server
    server_sock.listen(5)
    print("[SERVER] Listening on port 11119...")
    while True:
        # Accept incomming client connection
        client_conn, client_addr = server_sock.accept()
        # Create a new thread for the client
        client_thread = threading.Thread(target=process_client, args=(client_conn, client_addr))
        # Starting the client thread
        client_thread.start()

if __name__ == "__main__":
    start_server()

