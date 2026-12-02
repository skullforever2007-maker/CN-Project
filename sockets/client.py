import socket
import sys

ip = sys.argv[1]
c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
c.connect((ip, 9000))
c.sendall(b"hello from client")
print("Server replied:", c.recv(1024).decode())
input("Connected. Run 'ss -tnp' in another window, then press Enter to disconnect...")
c.close()
