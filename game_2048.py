import random
import numpy as np

class Game2048:
    def __init__(self, size=2):
        self.size = size
        self.reset()

    def reset(self):
        """Resetuje grę i zwraca początkowy stan."""
        self.board = np.zeros((self.size, self.size), dtype=int)
        self.score = 0
        self._add_random_tile()
        self._add_random_tile()
        return self.board.copy()

    def _add_random_tile(self):
        """Dodaje losowy kafelek (2 lub 4) na pustym polu."""
        empty_cells = list(zip(*np.where(self.board == 0)))
        if not empty_cells:
            return False
        y, x = random.choice(empty_cells)
        self.board[y, x] = 4 if random.random() < 0.1 else 2
        return True

    def _compress(self, row):
        """Przesuwa niezerowe elementy w lewo."""
        new_row = [i for i in row if i != 0]
        new_row += [0] * (self.size - len(new_row))
        return new_row

    def _merge(self, row):
        """Łączy sąsiadujące równe liczby."""
        for i in range(self.size - 1):
            if row[i] != 0 and row[i] == row[i + 1]:
                row[i] *= 2
                self.score += row[i]
                row[i + 1] = 0
        return row

    def _move_row_left(self, row):
        """Przesuwa i łączy jeden wiersz w lewo."""
        list_row = list(row) 
        list_row = self._compress(list_row)
        list_row = self._merge(list_row)
        list_row = self._compress(list_row)
        return list_row

    def move(self, direction):
        """
        Wykonuje ruch w danym kierunku.
        direction ∈ {'up', 'down', 'left', 'right'}
        Zwraca: (nowy_stan, reward, done)
        """
        old_board = self.board.copy()

        if direction == 'left':
            self.board = np.array([self._move_row_left(row) for row in self.board])
        elif direction == 'right':
            self.board = np.array([self._move_row_left(row[::-1])[::-1] for row in self.board])
        elif direction == 'up':
            self.board = self.board.T
            self.board = np.array([self._move_row_left(row) for row in self.board])
            self.board = self.board.T
        elif direction == 'down':
            self.board = self.board.T
            self.board = np.array([self._move_row_left(row[::-1])[::-1] for row in self.board])
            self.board = self.board.T
        else:
            raise ValueError("Nieprawidłowy kierunek: użyj 'up', 'down', 'left', 'right'.")

        changed = not np.array_equal(old_board, self.board)
        if changed:
            self._add_random_tile()

        done = not self._can_move()
        reward = self.score
        return self.board.copy(), reward, done

    def _can_move(self):
        """Sprawdza czy możliwy jest jakikolwiek ruch."""
        if np.any(self.board == 0):
            return True
        for y in range(self.size):
            for x in range(self.size - 1):
                if self.board[y, x] == self.board[y, x + 1]:
                    return True
                if self.board[x, y] == self.board[x + 1, y]:
                    return True
        return False

    def print_board(self):
        print(self.board)
        print(f"Score: {self.score}\n")


# ===== Przykładowe uruchomienie =====
if __name__ == "__main__":
    game = Game2048(size=2)
    game.print_board()

    while True:
        move = input("Ruch (w/s/a/d): ").strip().lower()
        mapping = {'w': 'up', 's': 'down', 'a': 'left', 'd': 'right'}
        if move not in mapping:
            print("Nieprawidłowy ruch!")
            continue

        board, reward, done = game.move(mapping[move])
        game.print_board()
        if done:
            print("Koniec gry!")
            break