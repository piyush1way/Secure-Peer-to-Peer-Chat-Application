Task 1: Client-Server Calculator

Summary:
- Implemented a client-server based calculator where the client sends mathematical expressions to the server.
- The server evaluates the expressions following BODMAS rules and sends the result back to the client.
- The client can send multiple expressions until it sends "END" to terminate the connection.

Execution Instructions:
1. Start the server by running the server script: `python server.py`.
2. Start the client by running the client script: `python client.py`.
3. Enter mathematical expressions in the client terminal (e.g., "3 + 5 * 2"). (seperated by space)
4. The server will evaluate the expression and return the result to the client.
5. Type "END" in the client terminal to close the connection and terminate the server.

Note: Ensure the server is running before starting the client.
References : - http://docs.python.org/3/library/socket.html
             - https://realpython.com/python-sockets/


Task 2: Peer-to-Peer Chat Application

Summary:
- Implemented a peer-to-peer (P2P) chat application where users can communicate directly after connecting through a central server.
- The server maintains a list of connected users, including their IP addresses and P2P listening ports.
- Users can request the list of connected users and initiate a chat session with any user.
- Chat sessions are conducted directly between users without server involvement, and messages are displayed in a formatted manner.
- The chat session ends when one user sends "EOM" (End of Message).

Execution Instructions:
1. Start the server by running the server script: `python server.py`.
2. Run the client script twice to simulate two users: `python client.py`.
3. Enter a unique username for each client when prompted.
4. Use the following options in the client terminal:
   - Option 1: List all connected users.
   - Option 2: Start a chat with a specific user by entering their username.
   - Option 3: Exit the application.
5. During a chat session, type messages to send and "EOM" to end the chat.

Note: Ensure the server is running before starting the clients.
References: - https://docs.python.org/3/library/threading.html
            - https://realpython.com/intro-to-python-threading/
            - https://en.wikipedia.org/wiki/Peer-to-peer


Task 3: Diffie-Hellman Key Exchange for Shared Secret

Summary:
- Implemented a secure key exchange mechanism using the Diffie-Hellman protocol between two users.
- Users establish a shared secret by exchanging public keys derived from private secrets and predefined prime (`p`) and generator (`g`) values.
- The shared secret is used to generate a consistent encryption key for both users, which can be used for AES or DES encryption.
- The key exchange process is integrated into the chat application from Task 2, ensuring secure communication.

Execution Instructions:
1. Set environment variables `P` (prime) and `Q` (generator) before running the program. For example:
   - On Linux/Mac: `export P=47 Q=11`
   - On Windows: `set P=47` and `set Q=11`
2. Start the server by running the server script: `python server.py`.
3. Run the client script twice to simulate two users: `python client.py`.
4. Enter a unique username for each client when prompted.
5. Use the following options in the client terminal:
   - Option 1: List all connected users.
   - Option 2: Start a chat with a specific user by entering their username.
   - Option 3: Exit.
6. During the chat session, the Diffie-Hellman key exchange will automatically occur, and the shared encryption key will be displayed in the terminal.
7. Verify that both users generate the same encryption key.

Note: Ensure the server is running before starting the clients, and the environment variables `P` and `Q` are set correctly.
References: - https://en.wikipedia.org/wiki/Diffie%E2%80%93Hellman_key_exchange
            

Task 4: Encrypting Messages - Securing Chat Communication Using AES

Summary:
- Implemented message encryption using AES (Advanced Encryption Standard) to ensure secure communication between users.
- The shared secret generated from the Diffie-Hellman key exchange (Task 3) is used as the encryption key.
- AES encryption operates in CBC (Cipher Block Chaining) mode, using a randomly generated Initialization Vector (IV) for each message.
- Messages are automatically encrypted before being sent and decrypted upon receipt.
- The encryption process is integrated into the chat application from Task 3.

Execution Instructions:
1. Set Environment Variables:
   - On Linux/Mac: export P=47 Q=11
   - On Windows: set P=47 and set Q=11
2. Start the server by running the server script: `python server.py`.
3. Run the client script twice to simulate two users: `python client.py`.
4. Enter a unique username for each client when prompted.
5. Use the following options in the client terminal:
   - Option 1: List all connected users.
   - Option 2: Start a chat with a specific user by entering their username.
   - Option 3: Exit the application.
6. Once a chat session starts, the Diffie-Hellman key exchange from Task 3 will establish a shared encryption key.
7. Chat Communication (Encrypted):
   - Messages are automatically encrypted using AES before being sent.
   - The terminal will display :
       - Sent plaintext and its corresponding ciphertext.
       - Received ciphertext and the decrypted plaintext.
8. Ending the Chat Session:
   - To terminate the chat, type EOM (End of Message).
   - The session will close, and users will return to the main menu.


Note:
- Ensure that the server is running before starting clients.
- The Diffie-Hellman key exchange must be completed before sending encrypted messages.
References : - https://pycryptodome.readthedocs.io/en/latest/
             - https://en.wikipedia.org/wiki/Advanced_Encryption_Standard
             
             
             
Note:
   - Since I am doing this assignment alone, all tasks are executed locally.
