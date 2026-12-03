import tkinter as tk
from tictactoe import Game

game = Game()
root = tk.Tk()
root.title("Tic Tac Toe")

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


buttons = []
for i in range(9):
    b = tk.Button(root, text=" ", font=("Arial", 32), width=3, height=1,
                  command=lambda i=i: click(i))
    b.grid(row=1 + i // 3, column=i % 3)
    buttons.append(b)

tk.Button(root, text="New game", command=restart).grid(row=4, column=0, columnspan=3)

root.mainloop()
