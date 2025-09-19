import socket
import threading
import os
import random
import time
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# AES ENCRYPTION
def aes_encrypt(text, aes_key):
    # Generate random 16 Byte initialization vector
    vec = os.urandom(16)  
    # Creating AES cipher object in CBC mode
    cipher_obj = AES.new(aes_key, AES.MODE_CBC, vec)
    # Pading and encrypting the plaintext
    encrypted_text = cipher_obj.encrypt(pad(text.encode(), AES.block_size))
    # Combining vec and the encrypted text and return them
    return vec + encrypted_text 

# AES DECRYPTION
def aes_decrypt(enc_data, aes_key): 
    # Extracting the 16-byte Initialization Vector
    iv = enc_data[:16]
    # Extracting the ciphertext
    cipher_text = enc_data[16:]
    # Seting up the AES cipher for decryption in CBC mode
    cipher_obj = AES.new(aes_key, AES.MODE_CBC, iv)
    # now removing padding to decrypte the cipehr text
    decrypted_text = unpad(cipher_obj.decrypt(cipher_text), AES.block_size)
    # at last decoding the decrypted bytes back into a string
    return decrypted_text.decode()

# Function for receiving encrypted messages then decrypting them and then display both ciphertext and plaintext on terminal
def receive_from_peer(peer_conn, chat_flag, aes_key):
    try:
        while chat_flag.is_set():
            data_chunk = peer_conn.recv(1024)
            if not data_chunk:
                print("\n[CHAT] Chat ended by peer.")
                chat_flag.clear()
                break
            # if EOM then terminate
            if data_chunk == b"EOM":
                print("\n[CHAT] Chat ended by peer.")
                chat_flag.clear()
                break
            try:
                plain_text = aes_decrypt(data_chunk, aes_key)
            except Exception as err:
                print(f"\n[ERROR] Decryption failed: {err}")
                chat_flag.clear()
                break
            # Displaying the received ciphertext and the decrypted message.
            print(f"\n[Received Cipher]: {data_chunk.hex()}")
            print(f"[Decrypted Plain]: {plain_text}")
            print("[Send]: ", end="", flush=True)
    except Exception as err:
        if chat_flag.is_set():
            print(f"\n[ERROR] Connection lost: {err}")
    finally:
        chat_flag.clear()

# Function for Synchronization of chat session between peers using SYNC/ACK protocol
def sync_chat(peer_conn, is_initiator):
    try:
        if is_initiator:
            # The sender who initiate connection sends a SYNC message and waits for an ACK reply
            peer_conn.send(b"SYNC")
            reply = peer_conn.recv(1024).decode().strip()
            return reply == "ACK"
        else:
            # The receiver waits for a SYNC message then sends an ACK reply
            incoming = peer_conn.recv(1024).decode().strip()
            if incoming == "SYNC":
                peer_conn.send(b"ACK")
                return True
        return False
    except Exception as err:
        print(f"[ERROR] sync_chat: {err}")
        return False

# Function to perform Difie Helman key exchange to derive a shared AES key and then start connection betwwn both users
def start_chat_session(peer_conn, chat_flag, is_initiator=False):
    # synchronising the chat 
    if not sync_chat(peer_conn, is_initiator):
        print("[ERROR] Failed to synchronize chat")
        peer_conn.close()
        return
    
    # Diffie–Hellman Key Exchange
    try:
        # getting the prime number and generator  from environment variables.
        # Defaults p = 47 and g = 11
        prime_num = int(os.environ.get("P", "47"))
        generator = int(os.environ.get("Q", "11"))
    except ValueError:
        print("[ERROR] Invalid environment variables for P and Q")
        peer_conn.close()
        return

    # Generating private secret  such that 2 <= a <= prime_num-2.
    private_secret = random.randint(2, prime_num - 2)

    if is_initiator:
        # The sender who started will computes its public key A = g^a mod p and sends it to receiver.
        my_public_val = pow(generator, private_secret, prime_num)
        print(f"[Send]: {my_public_val}")
        peer_conn.send(str(my_public_val).encode())
        peer_public_str = peer_conn.recv(1024).decode().strip()
        print(f"[Received]: {peer_public_str}")
        peer_public_val = int(peer_public_str)
    else:
        # The receiver first receives the sender  public key.
        peer_public_str = peer_conn.recv(1024).decode().strip()
        print(f"[Received]: {peer_public_str}")
        peer_public_val = int(peer_public_str)
        # Then computes its own public value B = g^b mod p and sends it to sender(initiator).
        my_public_val = pow(generator, private_secret, prime_num)
        print(f"[Send]: {my_public_val}")
        peer_conn.send(str(my_public_val).encode())

    # now calculating the shared secret key = B^a  mod p.
    shared_secret = pow(peer_public_val, private_secret, prime_num)
    print(f"[Info]: Shared secret computed: {shared_secret}")

    # Now deriving a 128 bit AES key from the shared secret.
    try:
        aes_key = shared_secret.to_bytes(16, byteorder='big')
    except OverflowError:
        # do padding with zeros if the shared secret is not big enough
        aes_key = shared_secret.to_bytes((shared_secret.bit_length() + 7) // 8, byteorder='big').rjust(16, b'\0')
    print(f"[Info]: Generated Encryption Key: {aes_key.hex()}")
 
    time.sleep(0.5)
    
    # setting that session as active.
    chat_flag.set()
    
    # Starting a thread to receive and decrypt messages.
    recv_thread = threading.Thread(target=receive_from_peer, args=(peer_conn, chat_flag, aes_key))
    recv_thread.daemon = True
    recv_thread.start()
    
    time.sleep(0.2)

    try:
        #  send messages.
        while chat_flag.is_set():
            user_input = input("[Send]: ").strip()
            if not chat_flag.is_set():
                break
            if user_input.upper() == "EOM":
                try:
                    peer_conn.send(b"EOM")
                except Exception:
                    pass
                print("[CHAT] Ending chat session...")
                chat_flag.clear()
                break
            if user_input:
                try:
                    # Encrypt the message 
                    encrypted_msg = aes_encrypt(user_input, aes_key)
                    # Display the plaintext that is sent and its corresponding ciphertext.
                    print(f"[Sent Plain]: {user_input}")
                    print(f"[Sent Cipher]: {encrypted_msg.hex()}")
                    peer_conn.send(encrypted_msg)
                except Exception as err:
                    print(f"[ERROR] Failed to send message: {err}")
                    chat_flag.clear()
                    break
    except Exception as err:
        print(f"[ERROR] {err}")
    finally:
        chat_flag.clear()
        try:
            peer_conn.close()
        except Exception:
            pass
        recv_thread.join(timeout=1)
        print("[CHAT] Returned to main menu")

# accept incoming chat requests on the listening socket.
def accept_incoming_chats(listen_sock, chat_flag):
    while True:
        try:
            peer_conn, peer_addr = listen_sock.accept()
            if not chat_flag.is_set():
                print(f"\n[CHAT] Incoming chat from {peer_addr}")
                # Starting a chat session as the receiver.
                start_chat_session(peer_conn, chat_flag, is_initiator=False)
            else:
                # If receiver already in a chat reject the new connection.
                peer_conn.close()
        except Exception:
            break

def main():
    # Connect to server.
    server_addr = ("127.0.0.1", 11119)
    # creating socket
    server_conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_conn.connect(server_addr)
    except Exception as err:
        print(f"[ERROR] Could not connect to server: {err}")
        return

    # listening socket for incoming peer to peer chat requests.
    listen_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listen_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listen_sock.bind(("0.0.0.0", 0))
    listen_sock.listen(1)
    my_listen_port = listen_sock.getsockname()[1]

    # storing info of user on server
    user_name = input("Enter your username: ")
    server_conn.send(f"{user_name} {my_listen_port}".encode())

    # starting thread to handle incoming chat requests.
    chat_flag = threading.Event()
    listen_thread = threading.Thread(target=accept_incoming_chats, args=(listen_sock, chat_flag))
    listen_thread.daemon = True
    listen_thread.start()

    # choices to user
    # 1 to get list of connected users
    # 2 to connect with user by entering  username
    # 3 to EXIT 
    while True:
        if not chat_flag.is_set():
            print("\nOptions:")
            print("1. List of Connected Users")
            print("2. Start Chat with User")
            print("3. Exit ")
            user_choice = input("Choose an option: ").strip()

            if user_choice == "1":
                server_conn.send(b"LIST")
                user_list = server_conn.recv(1024).decode()
                print("\nConnected Users:")
                print(user_list)
            elif user_choice == "2":
                target_user = input("Enter username to chat with: ").strip()
                server_conn.send(b"LIST")
                user_list = server_conn.recv(1024).decode()
                users_dict = {}
                for line in user_list.split('\n'):
                    if line.strip():
                        parts = line.split()
                        if len(parts) == 3:
                            users_dict[parts[0]] = (parts[1], int(parts[2]))
                if target_user not in users_dict:
                    print(f"[ERROR] User {target_user} not found")
                    continue

                peer_addr = users_dict[target_user]
                peer_conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                try:
                    peer_conn.connect(peer_addr)
                    print(f"[CHAT] Connected to {target_user}")
                    start_chat_session(peer_conn, chat_flag, is_initiator=True)
                except Exception as err:
                    print(f"[ERROR] Could not connect to {target_user}: {err}")
                    peer_conn.close()
            elif user_choice == "3":
                server_conn.send(b"EXIT")
                break
        else:
            time.sleep(0.1)
    server_conn.close()
    listen_sock.close()

if __name__ == "__main__":
    main()

