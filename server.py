import json
import socket
import sys
import threading
import secrets

from tictactoe import Game

game = Game()
clients = {}  # conn -> "X", "O", or None for spectators
lock = threading.Lock()  # guards game and clients; one thread per client

#new dictionaries for UDP chat connections and their associated tokens
chat_tokens = {}  # registration token -> TCP connection
udp_addresses = {} # TCP connection -> UDP address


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

        # Generate a UDP registration token for the client and store it in the chat_tokens dictionary
        chat_token = None
        if letter is not None:
            chat_token = secrets.token_bytes(16)  # Generate a random 16-byte token
            chat_tokens[chat_token] = conn  # Store the token with the associated TCP connection
        send(conn, {"type": "welcome", "player_letter": letter, "chat_token": chat_token.hex() if chat_token is not None else None})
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
            chat_tokens.pop(chat_token, None)  # Remove the token from the chat_tokens dictionary
            udp_addresses.pop(conn, None)  # Remove the UDP address associated with this TCP connection
        conn.close()
        print(f"{addr} ({letter or 'spectator'}) disconnected")

def relay_chat(udp_socket):
    while True:
        packet, address = udp_socket.recvfrom(4096)

        with lock:

            # Handle UDP registration
            if packet.startswith(b"R"):
                token = packet[1:]
                conn = chat_tokens.get(token)

                if (conn is not None and clients.get(conn) in ("X", "O")):
                    udp_addresses[conn] = address
                    udp_socket.sendto(b"A", address)
                    continue

            # Ignore unrecognized packet types
            if not packet.startswith(b"C"):
                continue

            # Identify the sending player
            sender = next((conn for conn, addr in udp_addresses.items() if addr == address and clients.get(conn) in ("X", "O")),None)

            if sender is None:
                continue

            # Forward encrypted message to the other player
            for conn, target in udp_addresses.items():
                if (conn != sender and clients.get(conn) in ("X", "O")):
                    udp_socket.sendto(packet, target)


def main(port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", port))
    server.listen()

    # Start a separate thread to handle UDP chat messages
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(("0.0.0.0", port))

    # Start a thread to relay chat messages
    threading.Thread(target=relay_chat, args=(udp_socket,), daemon=True).start()

    print(f"TCP listening on port {port}")
    print(f"UDP listening on port {port}")
    
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main(int(sys.argv[1]))
