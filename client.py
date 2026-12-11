import socket
import sys
import queue
import threading
import json
import os
from dotenv import load_dotenv
from encryption import encrypt_message, decrypt_message
from cryptography.exceptions import InvalidTag

load_dotenv()
CHAT_KEY = bytes.fromhex(os.environ("CHAT_KEY"))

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

class ServerConnection:
    def __init__ (self,host,port):
        #TCP socket connection to the server
        self._sock = socket.create_connection((host,port))
        self._queue = queue.Queue()

        #UDP socket connection to the server
        self._udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        self._udp_sock.connect((host,port))
        self._udp_sock.settimeout(1.0)  # Set a timeout for UDP socket operations

        self._chat_token = None
        self._chat_ready = threading.Event()
        self._closed = threading.Event()

        #TCP receiving thread
        self._reader = threading.Thread(target=self._read_loop, daemon=True)

        #UDP receiving thread
        self._chat_reader = threading.Thread(target=self._chat_read_loop, daemon=True)

        self._reader.start()
        self._chat_reader.start()

    def _read_loop(self):
       for line in self._sock.makefile("r"):
           msg = json.loads(line)

            # Allow the server to associate a player's UDP socket with their existing TCP session.
           if msg.get("type") == "welcome":
               token = msg.get("chat_token")

               if token is not None:
                   self._chat_token = bytes.fromhex(token)
           
           self._queue.put(msg)
           

    def send(self,msg):
        self._sock.sendall((json.dumps(msg) + "\n").encode())

    def send_chat(self, msg):
        if not self._chat_ready.is_set():
            raise RuntimeError("Chat is not ready yet. Please wait for the welcome message.")

        encrypted_message = encrypt_message(msg, CHAT_KEY)

        # Send the encrypted message over UDP with a "C" prefix
        # b"C" is a single byte indicating that this UDP packet contains a chat message. 
        # It allows the server to distinguish chat messages from registration messages.
        self._udp_sock.send(b"C" + encrypted_message)

    def receive(self):
        incoming_messages = []
        while True:
            try:
                incoming_messages.append(self._queue.get_nowait())
            except queue.Empty:
                return incoming_messages

    def close(self):
        try:
            self._sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self._sock.close()    