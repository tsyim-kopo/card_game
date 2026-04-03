import random

class MemoryCard:
    def __init__(self, symbol, id):
        self.symbol = symbol
        self.id = id

class MemoryBoard:
    def __init__(self):
        # 8 pairs of symbols
        symbols = ['🐶', '🐱', '🦊', '🐼', '🐯', '🦁', '🐮', '🐷']
        deck = symbols * 2
        random.shuffle(deck)
        
        # Create card objects
        self.cards = [MemoryCard(symbol, idx) for idx, symbol in enumerate(deck)]

    def get_card(self, index):
        return self.cards[index]
