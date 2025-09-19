import socket
import re  

# Function to check if a character is operator
def is_operator(c):
    operators = "+-*/%"
    return c in operators

# Function to check the operator precedence of operators
def precedence(op):
    if op in "+-":
        return 1
    if op in "*/%":
        return 2
    return 0

# Function to apply an operation on two numbers
def apply_operation(a, b, op):
    if op == "+":
        return a + b
    elif op == "-":
        return a - b
    elif op == "*":
        return a * b
    elif op == "/":
        if b != 0:
            return a / b
        else:
            return "ERROR: Division by Zero"
    elif op == "%":
        if b != 0:
            return a % b
        else:
            return "ERROR: Modulo by Zero"

# Function to evaluate expression with BODMAS rules and using stacks
def evaluate_expression(expression):
    try:
        # Removing the spaces before calculating expression
        expression = expression.strip()
        
        # Checking if operansds more than 20 print Expression has more than 20 operands
        tokens = expression.split()
        if ((len(tokens) + 1) // 2) > 20:
            return "ERROR: Expression has more than 20 operands."

        # Stack for numbers
        values = []  

        # Stack for operators
        operators = []  

        for token in tokens:
            # If token is an operator
            if token in "+-*/%":
                while operators and precedence(operators[-1]) >= precedence(token):
                    b = values.pop()
                    a = values.pop()
                    op = operators.pop()
                    values.append(apply_operation(a, b, op))
                operators.append(token)
            # parsing the expression
            else:
                try:
                    num = float(token)
                except:
                    return "ERROR: Expression is Invalid ... input again"
                values.append(num)

        # remaining operations
        while operators:
            b = values.pop()
            a = values.pop()
            op = operators.pop()
            values.append(apply_operation(a, b, op))

        result = values[0]
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return result
    
    except ZeroDivisionError:
        return "ERROR: Division by Zero"
    except:
        return "ERROR: Expression is Invalid ... Input the Expression again"

# Function to start the server
def start_server():
    # Creating a socket for the server
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
     # Binding the socket 
    server_socket.bind(("127.0.0.1", 11112))
    # listening for incoming connections (1 connction)
    server_socket.listen(1)
    print("Server is listening for incomming connections...")

    # Accepting a connection from a client
    conn, addr = server_socket.accept()
    print(f"Connected to {addr}")

    while True:
        try:
            # expression from the client
            data = conn.recv(1024).decode().strip()
            # Ignore empty data 
            if not data:
                continue  
            # if received END then terminate
            if data.upper() == "END":
                print("Received 'END' from user.....Terminating the client...Closing the server..")
                conn.close()
                break
            # evalute the expression
            result = evaluate_expression(data)
            #send result of expression to client
            conn.send(str(result).encode())

        except (ConnectionResetError, BrokenPipeError):
            print("Client disconnected. Closing server...")
            conn.close()
            break

# run server
if __name__ == "__main__":
    start_server()

