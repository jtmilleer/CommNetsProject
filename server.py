import json
import socket
import sys
import threading

from tictactoe import Game

game = Game()
clients = {}  # conn -> "X", "O", or None for spectators
lock = threading.Lock()  # guards game and clients; one thread per client


def send(conn, msg):
    conn.sendall((json.dumps(msg) + "\n").encode())


def broadcast_state():
    msg = {"type": "state",
           "game_state": {"board": game.board, "turn": game.turn, "winner": game.winner}}
    for conn in list(clients):
        try:
            send(conn, msg)
        except OSError:
            clients.pop(conn, None)


def handle_message(conn, letter, msg):
    """Apply one client message to the shared game. The caller holds the lock."""
    match msg:
        case {'type': 'move', 'square': int(square)}:
            if game.move(letter,square):
                print(f"Player {letter} moved to square {square}")
                broadcast_state()
            else:
                send(conn,{'type':'error', 'reason':'error'})
        case {'type': 'restart'}:
            game.reset()   
            broadcast_state() 
        case _ :
            pass


def handle(conn, addr):
    with lock:
        taken = set(clients.values())
        letter = next((m for m in "XO" if m not in taken), None)
        clients[conn] = letter
        send(conn, {"type": "welcome", "player_letter": letter})
        broadcast_state()
    print(f"{addr} connected as {letter or 'spectator'}")

    try:
        for line in conn.makefile("r"):
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                print(f"{addr} sent non-JSON: {line!r}")
                continue
            with lock:
                handle_message(conn, letter, msg)
    except OSError:
        pass
    finally:
        with lock:
            clients.pop(conn, None)
        conn.close()
        print(f"{addr} ({letter or 'spectator'}) disconnected")


def main(port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", port))
    server.listen()
    print(f"Listening on port {port}")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main(int(sys.argv[1]))
