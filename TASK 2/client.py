import socket
import threading
import time

# Handling receiving messages 
def receive_messages(peer_conn, chat_active):
    try:
        # check for messages while the chat is active between the users
        while chat_active.is_set():
            # decode received message from peer
            message = peer_conn.recv(1024).decode()

            # if received EOM end the chat
            if not message or message.strip() == "EOM":
                print("\n[CHAT] Chat ended by peer.")
                chat_active.clear()
                break

            # Displaying the received message.
            print(f"\n[Received]: {message}")
            
            # Prompt the user for input the meaasage
            print("[Send]: ", end="", flush=True)

    except Exception as error:
        # If error while receiving messages, print connection lost.
        if chat_active.is_set():
            print(f"\n[ERROR] Connection lost: {error}")

    finally:
        chat_active.clear()

# synchronizing chats between 2 users
def sync_chat(peer_conn, is_initiator):
    try:
        if is_initiator:
            # if current user send the mesage then send a SYNC signal and wait for ACK 
            peer_conn.send(b"SYNC")
            # decode
            response = peer_conn.recv(1024).decode()
            return response == "ACK"
        else:
            # If this user is receiving a chat request wait for SYNC and then send ACK
            signal = peer_conn.recv(1024).decode()
            if signal == "SYNC":
                peer_conn.send(b"ACK")
                return True
        return False
    except:
        return False

# Function to manage the chat session
def chat_session(peer_conn, chat_active, is_initiator=False):

    # Synchronize chat start between both connected users.
    if not sync_chat(peer_conn, is_initiator):
        print("[ERROR] Failed to synchronize chat")
        peer_conn.close()
        return

    # Mark chat as active.
    chat_active.set()
    
    # start thread to receive messages concurrently.
    recv_thread = threading.Thread(target=receive_messages, args=(peer_conn, chat_active))
    recv_thread.daemon = True
    recv_thread.start()

    try:
        # Continue sending messages till the chat is terminated.
        while chat_active.is_set():
            message = input("[Send]: ").strip()
            # Check if chat is teminated.
            if not chat_active.is_set():
                break
                
            # If the one user types EOM signal it to other user
            if message.upper() == "EOM":
                peer_conn.send("EOM".encode())
                print("[CHAT] Ending chat session...")
                chat_active.clear()
                break
                
            # Only send non-empty messages.
            if message:
                peer_conn.send(message.encode())
    except Exception as error:
        print(f"[ERROR] {error}")
    finally:
        # clear the active flag and close the peer connection.
        chat_active.clear()
        peer_conn.close()

# Handling incoming chat requests
def handle_incoming_chats(listener_conn, chat_active):
    while True:
        try:
            # Accept an incoming connection for a chat session
            peer_conn, peer_addr = listener_conn.accept()

            # if no chat is currently active then only start a new chat session .
            if not chat_active.is_set():
                print(f"\n[CHAT] Incoming chat from {peer_addr}")
                chat_session(peer_conn, chat_active, is_initiator=False)
            else:
                # If user already in a chat then reject the new connection.
                peer_conn.close()
        except Exception:
            break

def main():
    # Connect server.
    server_address = ("127.0.0.1", 11119)
    #create socket
    server_conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        server_conn.connect(server_address)
    except ConnectionRefusedError:
        print("[ERROR] Could not connect to server")
        return
    
    # Creating a listening socket for incoming peer to peer chat requests
    p2p_listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    p2p_listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # binding the addres
    p2p_listener.bind(("0.0.0.0", 0))
    p2p_listener.listen(1)
    # dynamically assigned port number 
    local_listen_port = p2p_listener.getsockname()[1]

    # enter your username to get register on server side
    username = input("Enter your username: ")
    server_conn.send(f"{username} {local_listen_port}".encode())

    # thread to handle any incoming chat requests.
    chat_active = threading.Event()
    listener_thread = threading.Thread(target=handle_incoming_chats, args=(p2p_listener, chat_active))
    listener_thread.daemon = True
    listener_thread.start()

    #  allow the user to list users, start a chat, or exit
    while True:
        if not chat_active.is_set():
            print("\nOptions:")
            print("1. List of Connected Users")
            print("2. Start Chat with User")
            print("3. Exit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                # Request the list of connected users from the server
                server_conn.send(b"LIST")
                user_list_response = server_conn.recv(1024).decode()
                print("\nConnected Users:")
                print(user_list_response)

            elif choice == "2":
                # Initiatiating a chat session by entering a target username.
                target_user = input("Enter username to chat with: ")
                server_conn.send(b"LIST")
                user_list_response = server_conn.recv(1024).decode()
                
                # Parsing the list of users into a dictionary 
                user_details = {}
                for line in user_list_response.split('\n'):
                    if line.strip():
                        parts = line.split()
                        if len(parts) == 3:
                            user_details[parts[0]] = (parts[1], int(parts[2]))

                # if user name not in serevr list then print user not found
                if target_user not in user_details:
                    print(f"[ERROR] User {target_user} not found")
                    continue

                # connect directly to the target user P2P socket
                peer_conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                try:
                    peer_address = user_details[target_user]
                    peer_conn.connect(peer_address)
                    print(f"[CHAT] Connected to {target_user}")
                    chat_session(peer_conn, chat_active, is_initiator=True)
                except Exception as error:
                    print(f"[ERROR] Could not connect to {target_user}: {error}")
                    peer_conn.close()

            elif choice == "3":
                # when entered choice is 3 then exit
                server_conn.send(b"EXIT")
                break

    # closing sockets
    server_conn.close()
    p2p_listener.close()

if __name__ == "__main__":
    main()

