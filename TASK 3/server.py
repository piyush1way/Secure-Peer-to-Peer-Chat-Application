import socket  
import threading

# Dictionary to store connected users
connected_users = {}

# Function to handle communication with a connected client
def handle_client(client_socket, addr):  
    try:
        # Receive data from the client
        data = client_socket.recv(1024).decode().strip()  
        # Split the received data
        parts = data.split() 
        # If len less than 2 i.e parts (username and port)
        if len(parts) < 2:  
            # Close the client socket
            client_socket.close()  
            return  
        
        # Extracting the username and client port number
        username, client_port = parts[0], int(parts[1])  
        if username in connected_users:  
            client_socket.send(b"Username already taken")  
            client_socket.close()  
            return  
        # store the client in the dictionary
        connected_users[username] = (addr[0], client_port)  
        print(f"[SERVER] {username} connected from {addr[0]}:{client_port}") 
        # listen requests from the client 
        while True:  
            # Received a request from the client
            request = client_socket.recv(1024).decode().strip() 
            if not request:  
                break  
            if request == "LIST":  
                user_list_items = []
                for user, (ip, port) in connected_users.items():
                    user_list_items.append(f"{user} {ip} {port}")
                user_list = "\n".join(user_list_items) 
                # Send the user list to the client
                client_socket.send(user_list.encode())  
            elif request == "EXIT": 
                break  
    except Exception as e: 
        print(f"[ERROR] {e}") 
    finally:
        if 'username' in locals():
            print(f"[SERVER] {username} disconnected") 
            # Remove the user from the dictionary
            connected_users.pop(username, None) 
        client_socket.close()  # Close the client socket

# Function to start the server and listen for connections
def start_server(): 
    # Create a socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  
    # Bind the socket
    server.bind(("0.0.0.0", 11119))  
    # upto 5 connections
    server.listen(5)  
    print("[SERVER] Listening on port 11119...") 
    #accept new client connections
    while True:  
        client_socket, addr = server.accept() 
        # Creating a new thread for the client
        thread = threading.Thread(target=handle_client, args=(client_socket, addr))
        # Start thread to handle the client
        thread.start()  

if __name__ == "__main__":  
    start_server() 

