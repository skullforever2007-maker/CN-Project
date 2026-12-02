import socket
import sys

host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = 9000

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((host, PORT))
s.listen()
print(f"Server listening on {host}:{PORT}")

while True:
    conn, (client_ip, client_port) = s.accept()
    print(f"Client connected: {client_ip}:{client_port}")
    message = conn.recv(1024).decode()
    print(f"Message received: {message}")
    server_ip = conn.getsockname()[0]
    reply = "LOCAL" if client_ip == "127.0.0.1" or client_ip == server_ip else "REMOTE"
    conn.sendall(reply.encode())
    print(f"Replied: {reply}")
    conn.recv(1024)   # waits here until the client disconnects
    conn.close()
    print("Client disconnected")
