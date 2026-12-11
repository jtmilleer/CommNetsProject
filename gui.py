import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from client import ServerConnection
import sys



"""
status = tk.Label(root, text="X's turn", font=("Arial", 16))
status.grid(row=0, column=0, columnspan=3)


def click(square):
    if game.move(game.turn, square):
        refresh()


def refresh():
    for i, b in enumerate(buttons):
        b.config(text=game.board[i])
    if game.winner == "Tie":
        status.config(text="Tie!")
    elif game.winner:
        status.config(text=f"{game.winner} wins!")
    else:
        status.config(text=f"{game.turn}'s turn")


def restart():
    global game
    game = Game()
    refresh()
"""

class TicTacToeGUI:
    def __init__(self,root,server):
        self._root = root
        self._server = server
        self._game_state = None
        self._player_letter = None
        self._build_widgets()
        self._poll()

    def handle(self,msg):
        match msg['type']:
            case 'welcome':
                self._player_letter = msg['player_letter']

                if self._player_letter is None:
                    self.player_label.config(text="Spectator")
                    self._append_chat("System", "Spectators cannot send chat messages.")
                else:
                    self.player_label.config(text=f"You are Player {self._player_letter}")

                    self.chat_input.config(state=tk.NORMAL)
                    self.send_button.config(state=tk.NORMAL)

                    self._append_chat("System",f"Welcome! You are Player {self._player_letter}.")
            case 'state':
                self._game_state = msg['game_state']
            case 'chat':
                self._append_chat("Opponent", msg['message'])
            case _:
                pass
        self.refresh()

    def refresh(self):
        if self._game_state is None:
            self.status.config(text='Connecting...')
            return

        for i,b in enumerate(self.buttons):
            b.config(text=self._get_board()[i])

        winner, turn = self._game_state['winner'], self._game_state['turn']
        if winner == 'Tie':
            self.status.config(text='Tie!')
        elif winner:
            self.status.config(text=f'{winner} wins!')
        else:
            self.status.config(text=f"{turn}'s turn")

    def _get_board(self):
        return self._game_state['board']

    def click(self, square):
        self._server.send({'type': 'move', 'square': square})

    def restart(self):
        self._server.send({'type': 'restart'})

    # -----------------------------------------
    # Chat functionality
    # -----------------------------------------

    def _send_chat(self, event=None):
        message = self.chat_input.get().strip()

        if not message:
            return

        if len(message.encode("utf-8")) > 1000:
            self._append_chat("System", "Message is too long.")
            return

        try:
            # Encrypt and send through client.py
            self._server.send_chat(message)

        except (RuntimeError, OSError) as error:
            self._append_chat("System", str(error))
            return

        # Display our own outgoing message
        self._append_chat("You", message)

        # Clear the input field
        self.chat_input.delete(0, tk.END)

    def _append_chat(self, sender, message):
        # Temporarily enable editing
        self.chat_history.config(state=tk.NORMAL)

        # Insert sender and message
        self.chat_history.insert(tk.END, f"{sender}: ", sender)

        self.chat_history.insert(tk.END, f"{message}\n\n")

        # Make chat history read-only again
        self.chat_history.config(state=tk.DISABLED)

        # Automatically scroll to newest message
        self.chat_history.see(tk.END)


    # Poll incoming TCP and UDP messages from the server and handle them accordingly
    def _poll(self):
        for msg in self._server.receive():
            self.handle(msg)
        self._root.after(50, self._poll)

    def _build_widgets(self):
         # Game container
        game_frame = tk.Frame(self._root, padx=15, pady=15)
        game_frame.grid(row=0, column=0, sticky="n")

        # Chat container
        chat_frame = tk.Frame(self._root, padx=15, pady=15)
        chat_frame.grid(row=0, column=1, sticky="nsew")

        self._root.columnconfigure(1, weight=1)
        self._root.rowconfigure(0, weight=1)

        # -------------------------------------
        # Tic Tac Toe board
        # -------------------------------------

        self.status = tk.Label(
            game_frame,
            text="Connecting...",
            font=("Arial", 16)
        )

        self.status.grid(
            row=0, column=0, columnspan=3, pady=(0, 5)
        )

        self.player_label = tk.Label(
            game_frame,
            text="Waiting for player assignment...",
            font=("Arial", 10)
        )

        self.player_label.grid(
            row=1, column=0, columnspan=3, pady=(0, 10)
        )

        self.buttons = []

        for i in range(9):
            b = tk.Button(
                game_frame,
                text=" ",
                font=("Arial", 32),
                width=3,
                height=1,
                command=lambda i=i: self.click(i)
            )

            b.grid(
                row=2 + i // 3,
                column=i % 3
            )

            self.buttons.append(b)

        tk.Button(
            game_frame,
            text="New game",
            command=self.restart
        ).grid(
            row=5,
            column=0,
            columnspan=3,
            pady=10,
            sticky="ew"
        )

        # -------------------------------------
        # Chatroom
        # -------------------------------------

        tk.Label(
            chat_frame,
            text="Live Chat",
            font=("Arial", 16, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            pady=(0, 10)
        )

        # Scrollable chat history
        self.chat_history = ScrolledText(
            chat_frame,
            width=35,
            height=18,
            font=("Arial", 11),
            wrap=tk.WORD,
            state=tk.DISABLED
        )

        self.chat_history.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="nsew",
            pady=(0, 10)
        )

        # Different colors for message senders
        self.chat_history.tag_config(
            "You",
            foreground="blue",
            font=("Arial", 11, "bold")
        )

        self.chat_history.tag_config(
            "Opponent",
            foreground="red",
            font=("Arial", 11, "bold")
        )

        self.chat_history.tag_config(
            "System",
            foreground="gray",
            font=("Arial", 11, "italic")
        )

        # Message input field
        self.chat_input = tk.Entry(
            chat_frame,
            font=("Arial", 11),
            state=tk.DISABLED
        )

        self.chat_input.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(0, 5)
        )

        # Press Enter to send
        self.chat_input.bind("<Return>", self._send_chat)

        # Send button
        self.send_button = tk.Button(
            chat_frame,
            text="Send",
            command=self._send_chat,
            state=tk.DISABLED
        )

        self.send_button.grid(row=2, column=1)

        # Encryption information
        tk.Label(
            chat_frame,
            text="AES-GCM Encrypted Chat | UDP",
            font=("Arial", 9),
            fg="green"
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            pady=(8, 0)
        )

        chat_frame.columnconfigure(0, weight=1)
        chat_frame.rowconfigure(1, weight=1)




if __name__ == '__main__':
    port = int(sys.argv[1])
    host = sys.argv[2] if len(sys.argv) > 2 else 'localhost'
    conn = ServerConnection(host,port)

    root = tk.Tk()
    root.title("Tic Tac Toe")
    root.minsize(650, 400)

    TicTacToeGUI(root, conn)

    try:
        root.mainloop()
    finally:
        conn.close()
