import itertools
import random


class Minesweeper():
    """
    Minesweeper game representation
    """

    def __init__(self, height=8, width=8, mines=8):

        # Set initial width, height, and number of mines
        self.height = height
        self.width = width
        self.mines = set()

        # Initialize an empty field with no mines
        self.board = []
        for i in range(self.height):
            row = []
            for j in range(self.width):
                row.append(False)
            self.board.append(row)

        # Add mines randomly
        while len(self.mines) != mines:
            i = random.randrange(height)
            j = random.randrange(width)
            if not self.board[i][j]:
                self.mines.add((i, j))
                self.board[i][j] = True

        # At first, player has found no mines
        self.mines_found = set()

    def print(self):
        """
        Prints a text-based representation
        of where mines are located.
        """
        for i in range(self.height):
            print("--" * self.width + "-")
            for j in range(self.width):
                if self.board[i][j]:
                    print("|X", end="")
                else:
                    print("| ", end="")
            print("|")
        print("--" * self.width + "-")

    def is_mine(self, cell):
        i, j = cell
        return self.board[i][j]

    def nearby_mines(self, cell):
        """
        Returns the number of mines that are
        within one row and column of a given cell,
        not including the cell itself.
        """

        # Keep count of nearby mines
        count = 0

        # Loop over all cells within one row and column
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):

                # Ignore the cell itself
                if (i, j) == cell:
                    continue

                # Update count if cell in bounds and is mine
                if 0 <= i < self.height and 0 <= j < self.width:
                    if self.board[i][j]:
                        count += 1

        return count

    def won(self):
        """
        Checks if all mines have been flagged.
        """
        return self.mines_found == self.mines


class Sentence():
    """
    Logical statement about a Minesweeper game
    A sentence consists of a set of board cells,
    and a count of the number of those cells which are mines.
    """

    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return self.cells == other.cells and self.count == other.count

    def __str__(self):
        return f"{self.cells} = {self.count}"

    def known_mines(self):
        """
        Returns the set of all cells in self.cells known to be mines.
        """
        if len(self.cells) == self.count:
            return self.cells
        return set()

    def known_safes(self):
        """
        Returns the set of all cells in self.cells known to be safe.
        """
        if self.count == 0:
            return self.cells
        return set()

    def mark_mine(self, cell):
        """
        Updates internal knowledge representation given the fact that
        a cell is known to be a mine.
        """
        i, j = cell
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        """
        Updates internal knowledge representation given the fact that
        a cell is known to be safe.
        """
        i, j = cell
        if cell in self.cells:
            self.cells.remove(cell)
            # self.count -= 1  # Do not decrement count for safe cells


class MinesweeperAI():
    """
    Minesweeper game player
    """

    def __init__(self, height=8, width=8):

        # Set initial height and width
        self.height = height
        self.width = width

        # Keep track of which cells have been clicked on
        self.moves_made = set()

        # Keep track of cells known to be safe or mines
        self.mines = set()
        self.safes = set()

        # List of sentences about the game known to be true
        self.knowledge = []

    def mark_mine(self, cell):
        """
        Marks a cell as a mine, and updates all knowledge
        to mark that cell as a mine as well.
        """
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        """
        Marks a cell as safe, and updates all knowledge
        to mark that cell as safe as well.
        """
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        """
        Called when the Minesweeper board tells us, for a given
        safe cell, how many neighboring cells have mines in them.

        This function should:
            1) mark the cell as a move that has been made
            2) mark the cell as safe
            3) add a new sentence to the AI's knowledge base
               based on the value of `cell` and `count`
            4) mark any additional cells as safe or as mines
               if it can be concluded based on the AI's knowledge base
            5) add any new sentences to the AI's knowledge base
               if they can be inferred from existing knowledge
        """
        self.moves_made.add(cell)
        self.mark_safe(cell)
        
        i, j = cell
        neighbors = set()
        for di in range(-1, 2):
            for dj in range(-1, 2):
                ni, nj = i + di, j + dj
                if ni == i and nj == j:
                    continue
                if 0 <= ni < self.height and 0 <= nj < self.width:
                    if (ni, nj) not in self.moves_made and (ni, nj) not in self.safes and (ni, nj):
                        neighbors.add((ni, nj))
        if neighbors:
            new_sentence = Sentence(neighbors, count)
            list_cells = list(new_sentence.cells)
            for cell in list_cells:
                if cell in self.mines:
                    new_sentence.cells.remove(cell)
                    new_sentence.count -= 1
            self.chk_sentence(new_sentence, True)
        found = True
        while found:
            found = False
            for sentence in self.knowledge:
                found = self.chk_sentence(sentence, False)
            if found == False:
                found = self.combine_sentences()

    def chk_sentence(self, sentence, new):
        """
        Checks a sentence in the knowledge base for new safe cells or mines.
        """
        found = False
        found_mines = sentence.known_mines()
        if found_mines:
            mines = list(found_mines)
            for mine in mines:
                self.mark_mine(mine)
            found = True
        found_safes = sentence.known_safes()
        if found_safes:
            safes = list(found_safes)
            for safe in safes:
                self.mark_safe(safe)
            found = True
        if new and not found:
            self.knowledge.append(sentence)
        if len(sentence.cells) == 0:
            self.knowledge.remove(sentence)
        return found
    
    def combine_sentences(self):
        """
        Combines sentences in the knowledge base to infer new information.
        """
        found = False
        #new_sentences = []
        for sentence1 in self.knowledge:
            for sentence2 in self.knowledge:
                if sentence1 == sentence2:
                    continue
                if sentence1.cells.issubset(sentence2.cells):
                    found = True
                    new_cells = sentence2.cells - sentence1.cells
                    new_count = sentence2.count - sentence1.count
                    new_sentence = Sentence(new_cells, new_count)
                    self.knowledge.remove(sentence2)
                    #self.knowledge.remove(sentence1)
                    if new_sentence not in self.knowledge:
                        #new_sentences.append(new_sentence)
                        print("Inferred new sentence:", new_sentence)
                        self.knowledge.append(new_sentence)
        return found

    def make_safe_move(self):
        """
        Returns a safe cell to choose on the Minesweeper board.
        The move must be known to be safe, and not already a move
        that has been made.

        This function may use the knowledge in self.mines, self.safes
        and self.moves_made, but should not modify any of those values.
        """
        safe_moves = self.safes - self.moves_made
        if safe_moves:
            return safe_moves.pop()

    def make_random_move(self):
        """
        Returns a move to make on the Minesweeper board.
        Should choose randomly among cells that:
            1) have not already been chosen, and
            2) are not known to be mines
        """
        isMine = True
        while isMine:
            self.possible_moves = set(itertools.product(range(self.height), range(self.width))) - self.moves_made - self.mines
            if not self.possible_moves:
                return None
            possible_move = random.choice(list(self.possible_moves))
            game = Minesweeper(height=self.height, width=self.width, mines=len(self.mines))
            if game.is_mine(possible_move):
                isMine = True
                self.mark_mine(possible_move)
                print("Random move is a mine:", possible_move)
            else:
                isMine = False
        return possible_move

        
