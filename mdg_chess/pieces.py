import unicodedata
from . import movements

class Piece():

    def __init__(self, white: bool):
        self.fen_code = ''
        self.name = ''
        self.white = white
        self.captured = False
        self.location: str = ''
        self.points = 0
        self.move_strategies = []
    

    @property
    def color(self):
        if self.white:
            return('White')
        else:
            return('Black')
    

    @property
    def FEN (self):
        if self.white:
            return(self.fen_code.upper())
        return(self.fen_code.lower())


    def __str__(self):
        name = self.color.upper() + ' CHESS ' + self.name.upper()
        u_piece = unicodedata.lookup(name)
        return(f'{u_piece}')


class Bishop (Piece):
    def __init__(self, white: bool):
        super().__init__(white)
        self.fen_code = 'b'
        self.name = 'Bishop'
        self.points = 3
        self.move_strategies = [movements.Diagonal()]


class King (Piece):
    def __init__(self, white: bool):
        super().__init__(white)
        self.fen_code = 'k'
        self.name = 'King'
        self.move_strategies = [movements.Straight(range=1), movements.Diagonal(range=1), movements.Castles()]


class Knight (Piece):
    def __init__(self, white: bool):
        super().__init__(white)
        self.fen_code = 'n'
        self.name = 'Knight'
        self.points = 3
        self.move_strategies = [movements.Horsey()]


class Pawn (Piece):
    def __init__(self, white: bool):
        super().__init__(white)
        self.fen_code = 'p'
        self.name = 'Pawn'
        self.points = 1
        self.move_strategies = [movements.Pawn()]


class Queen (Piece):
    def __init__(self, white: bool):
        super().__init__(white)
        self.fen_code = 'q'
        self.name = 'Queen'
        self.points = 9
        self.move_strategies = [movements.Straight(), movements.Diagonal()]


class Rook (Piece):
    def __init__(self, white: bool):
        super().__init__(white)
        self.fen_code = 'r'
        self.name = 'Rook'
        self.points = 5
        self.move_strategies = [movements.Straight()]
