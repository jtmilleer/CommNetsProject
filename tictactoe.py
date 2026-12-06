WINS = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]


class Game:

    def __init__(self):
        self.reset()

    def reset(self):
        """Start a new game in place, so every reference to this Game sees it."""
        self.board = [" "] * 9
        self.turn = "X"
        self.winner = None  # "X", "O", "Tie", or None while playing

    def move(self, player, square):
        """Try a move. Returns True if it was legal and applied."""
        if self.winner or player != self.turn or not 0 <= square < 9 or self.board[square] != " ":
            return False
        self.board[square] = player
        if any(self.board[a] == self.board[b] == self.board[c] == player for a, b, c in WINS):
            self.winner = player
        elif " " not in self.board:
            self.winner = "Tie"
        else:
            self.turn = "O" if player == "X" else "X"
        return True

    def show(self):
        return "\n".join("|".join(self.board[i:i+3]) for i in (0, 3, 6))


class Player:
    
    def __init__(self, mark):
        self.mark = mark

    def get_move(self, game):
        return int(input(f"{self.mark}, pick 1-9: ")) - 1

    def update(self, game):
        print(game.show())


def play(players):
    game = Game()
    while not game.winner:
        current = players[game.turn]
        current.update(game)
        while not game.move(current.mark, current.get_move(game)):
            print("Invalid move, try again.")
    for p in players.values():
        p.update(game)
    print("Tie!" if game.winner == "Tie" else f"{game.winner} wins!")


if __name__ == "__main__":
    play({"X": Player("X"), "O": Player("O")})
