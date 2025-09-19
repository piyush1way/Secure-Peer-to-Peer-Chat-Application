import socket

# client code for task 1 i.e run the client to send the expression to server
def run_client():
    # creating the socket object for the client to communicate with the  (TCP)
    client_connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Connecting to server using its IP address and port
    client_connection.connect(("127.0.0.1", 11112))

    # input until the user type END
    while True:
        user_expression = input("Enter your expression: ").strip()

        if not user_expression:
            continue  

        # Sending expression to the server after encoding it to bytes
        client_connection.send(user_expression.encode())
        
        # If the user types END string then break the loop and terminate the client
        if user_expression.upper() == "END":
            print("Closing the connection...")
            client_connection.close()
            break

        # Receiving the answer of expression from the server then decode it to a string 
        server_response = client_connection.recv(1024).decode().strip()
        # print it on terminal of client
        print(f"RESULT: {server_response}")

if __name__ == "__main__":
    run_client()

