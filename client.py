import socket
import sys
import os

def main(host, port):
    with socket.create_connection((host, port)) as sock:
        reader = sock.makefile("r")
        print(reader.readline().strip())
        while True:
            msg = input("> ")
            if msg == "quit":
                break
            sock.sendall((msg + "\n").encode())
            print(reader.readline().strip())


if __name__ == "__main__":
    port = int(sys.argv[1])
    host = sys.argv[2] if len(sys.argv) > 2 else "localhost"
    main(host, port)
