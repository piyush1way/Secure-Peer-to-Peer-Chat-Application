import socket
import threading
import os
import random
import time

# Function to manage the received messages
def receive_messages(peer_socket, chat_active):
    try:
        # while the chat session is active
        while chat_active.is_set():
            # Receive data and decode it.
            message = peer_socket.recv(1024).decode().strip()
            # If EOM, then end the chat.
            if not message or message.upper() == "EOM":
                print("\n[CHAT] Chat ended by peer.")
                chat_active.clear()
                break
            # Print the received message.
            print(f"\n[Received]: {message}")
            print("[Send]: ", end="", flush=True)
    except Exception as e:
        # If error occurs while receiving, print an error message.
        if chat_active.is_set():
            print(f"\n[ERROR] Connection lost: {e}")
    finally:
        chat_active.clear()

# Function to synchronioze the chat session using  SYNC ACK protocol
def sync_chat(peer_socket, is_initiator):
    try:
        if is_initiator:
            # If this peer is the one sending i.e initating then send a SYNC message
            peer_socket.send(b"SYNC")
            # Waiting for an ACK reply from the user
            response = peer_socket.recv(1024).decode().strip()
            return response == "ACK"
        else:
            # If this peer is the receiver then wait for the SYNC signal
            signal = peer_socket.recv(1024).decode().strip()
            # When SYNC is received then send back an ACK
            if signal == "SYNC":
                peer_socket.send(b"ACK")
                return True
        return False
    except Exception as e:
        print(f"[ERROR] sync_chat: {e}")
        return False

# Function to manage the chat sesion and using Diffie Helman key exchange to compute a shared secret
def chat_session(peer_socket, chat_active, is_initiator=False):
    # synchronising the chat session between both users
    if not sync_chat(peer_socket, is_initiator):
        print("[ERROR] Failed to synchronize chat")
        peer_socket.close()
        return
    
    # Diffie–Hellman Key Exchange
    try:
        # getting the prime number and generator from environment variables 
        # default values p=47 and g=11.
        p = int(os.environ.get("P", "47"))
        g = int(os.environ.get("Q", "11"))
    except ValueError:
        print("[ERROR] Invalid environment variables for P and Q")
        peer_socket.close()
        return

    # Generating private secret (a random integer between 2 and p-2).
    secret = random.randint(2, p - 2)
    
    if is_initiator:
        # If sending or initiating the chat the calculate the public key i.e (A = g^a mod p) and send it
        public_value = pow(g, secret, p)
        print(f"[Send]: {public_value}")
        peer_socket.send(str(public_value).encode())
        # Wait for receiver public key
        peer_public_str = peer_socket.recv(1024).decode().strip()
        print(f"[Received]: {peer_public_str}")
        peer_public = int(peer_public_str)
    else:
        # If receiving the chat request first get the sender public key
        peer_public_str = peer_socket.recv(1024).decode().strip()
        print(f"[Received]: {peer_public_str}")
        peer_public = int(peer_public_str)
        # calculating  public key (B = g^a mod p) and send it 
        public_value = pow(g, secret, p)
        print(f"[Send]: {public_value}")
        peer_socket.send(str(public_value).encode())

    # calculating the shared secret using the peer public key
    shared_secret = pow(peer_public, secret, p)
    print(f"[Info]: Shared secret computed: {shared_secret}")

    # Using the shared secret 
    random.seed(shared_secret)
    encryption_key = random.getrandbits(128)
    print(f"[Info]: Generated Encryption Key: {hex(encryption_key)}")


    time.sleep(0.2)

    # set chat session as active.
    chat_active.set()

    # Starting a new thread to receive messages 
    recv_thread = threading.Thread(target=receive_messages, args=(peer_socket, chat_active))
    recv_thread.daemon = True
    recv_thread.start()

    try:
        # send messages from this peer.
        while chat_active.is_set():
            message = input("[Send]: ").strip()
            # If chat has become inactive exit the loop.
            if not chat_active.is_set():
                break
            # If EOM then send then terminate
            if message.upper() == "EOM":
                try:
                    peer_socket.send("EOM".encode())
                except Exception:
                    pass
                print("[CHAT] Ending chat session...")
                chat_active.clear()
                break
            if message:
                try:
                    # Send the message to the connected peer.
                    peer_socket.send(message.encode())
                except Exception as e:
                    print(f"[ERROR] Failed to send message: {e}")
                    chat_active.clear()
                    break
    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        chat_active.clear()
        try:
            peer_socket.close()
        except Exception:
            pass
        recv_thread.join(timeout=1)
        print("[CHAT] Returned to main menu")

# function for the listens for incoming chat requests hence so when a new request is received, it starts a chat session as the receiver.
def handle_incoming_chats(listen_socket, chat_active):
    while True:
        try:
            peer_socket, addr = listen_socket.accept()
            if not chat_active.is_set():
                print(f"\n[CHAT] Incoming chat from {addr}")
                chat_session(peer_socket, chat_active, is_initiator=False)
            else:
                # If the chat session is already active rhen reject the new connection.
                peer_socket.close()
        except Exception:
            break

# function to handles connection with server
def main():
    # Connect to server 
    server_address = ("127.0.0.1", 11119)
    # create a scocket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.connect(server_address)
    except Exception as e:
        print(f"[ERROR] Could not connect to server: {e}")
        return

    # listening socket for peer-to-peer chat requests
    listen_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listen_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # Bind the socket
    listen_socket.bind(("0.0.0.0", 0))
    listen_socket.listen(1)
    my_port = listen_socket.getsockname()[1]

    # store client info with the server 
    username = input("Enter your username: ")
    server_socket.send(f"{username} {my_port}".encode())

    # Starting thread to handle any request of incomming chat
    chat_active = threading.Event()
    listen_thread = threading.Thread(target=handle_incoming_chats, args=(listen_socket, chat_active))
    listen_thread.daemon = True
    listen_thread.start()

    # 1 to get list of connected users
    # 2 to start the chat with connected user
    # 3 for Exit
    while True:
        if not chat_active.is_set():
            print("\nOptions:")
            print("1. List Users")
            print("2. Start Chat")
            print("3. Exit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                # Requesting the list of connected users from the server
                server_socket.send(b"LIST")
                users = server_socket.recv(1024).decode()
                print("\nConnected Users:")
                print(users)
            elif choice == "2":
                target = input("Enter username to chat with: ").strip()
                server_socket.send(b"LIST")
                users = server_socket.recv(1024).decode()
                user_info = {}
                for line in users.split('\n'):
                    if line.strip():
                        parts = line.split()
                        if len(parts) == 3:
                            user_info[parts[0]] = (parts[1], int(parts[2]))
                if target not in user_info:
                    print(f"[ERROR] User {target} not found")
                    continue

                # Establishing a connection to the target user peer socket
                peer_addr = user_info[target]
                peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                try:
                    peer_socket.connect(peer_addr)
                    print(f"[CHAT] Connected to {target}")
                    # Start the chat session
                    chat_session(peer_socket, chat_active, is_initiator=True)
                except Exception as e:
                    print(f"[ERROR] Could not connect to {target}: {e}")
                    peer_socket.close()
            elif choice == "3":
                server_socket.send(b"EXIT")
                break
        else:
            time.sleep(0.1)
    server_socket.close()
    listen_socket.close()

if __name__ == "__main__":
    main()


