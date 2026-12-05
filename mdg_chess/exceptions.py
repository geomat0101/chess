
class ChessError (Exception):
    pass

class NotYourMoveError (ChessError):
    pass

class InvalidMoveError (ChessError):
    pass

class InvalidFEN (ChessError, ValueError):
    pass
