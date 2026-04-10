import random

class MemoryCard:
    def __init__(self, symbol, id):
        self.symbol = symbol
        self.id = id

class MemoryBoard:
    DIFFICULTIES = {
        "Easy": {"pairs": 8, "cols": 4},
        "Normal": {"pairs": 12, "cols": 4},
        "Hard": {"pairs": 18, "cols": 6}
    }

    def __init__(self, difficulty="Easy"):
        self.difficulty = difficulty
        settings = self.DIFFICULTIES.get(difficulty, self.DIFFICULTIES["Easy"])
        self.pairs = settings["pairs"]
        self.cols = settings["cols"]
        self.total_cards = self.pairs * 2

        # 18 possible symbols
        all_symbols = [
            '🐶', '🐱', '🦊', '🐼', '🐯', '🦁', '🐮', '🐷',
            '🐸', '🐒', '🐔', '🐧', '🦅', '🦉', '🦇', '🐺', '🐗', '🐴'
        ]
        
        # Select required number of pairs
        symbols = all_symbols[:self.pairs]
        deck = symbols * 2
        random.shuffle(deck)
        
        # Create card objects
        self.cards = [MemoryCard(symbol, idx) for idx, symbol in enumerate(deck)]

    def get_card(self, index):
        return self.cards[index]
