import tkinter as tk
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

    def _poll(self):
        for msg in self._server.receive():
            self.handle(msg)
        self._root.after(50, self._poll)

    def _build_widgets(self):
        self.status = tk.Label(self._root, text='Connecting...', font=('Arial', 16))
        self.status.grid(row=0, column=0, columnspan=3)

        self.buttons = []
        for i in range(9):
            b = tk.Button(self._root, text=' ', font=('Arial', 32), width=3, height=1,
                          command=lambda i=i: self.click(i))
            b.grid(row=1 + i // 3, column=i % 3)
            self.buttons.append(b)

        tk.Button(self._root, text='New game', command=self.restart).grid(
            row=4, column=0, columnspan=3)




if __name__ == '__main__':
    port = int(sys.argv[1])
    host = sys.argv[2] if len(sys.argv) > 2 else 'localhost'
    conn = ServerConnection(host,port)

    root = tk.Tk()
    root.title("Tic Tac Toe")
    TicTacToeGUI(root, conn)

    root.mainloop()
