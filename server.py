import socket
import sys
import threading


def handle(conn, addr, player):
    print(f"Player {player} connected from {addr}")
    with conn:
        conn.sendall(f"Welcome, player {player}!\n".encode())
        for line in conn.makefile("r"):
            msg = line.strip()
            print(f"Player {player} says: {msg}")
            conn.sendall(f"Server got: {msg}\n".encode())
    print(f"Player {player} disconnected")


def main(port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", port))
    server.listen()
    print(f"Listening on port {port}")
    player = 0
    while True:
        conn, addr = server.accept()
        player += 1
        threading.Thread(target=handle, args=(conn, addr, player), daemon=True).start()


if __name__ == "__main__":
    main(int(sys.argv[1]))
