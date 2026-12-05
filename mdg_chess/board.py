
import copy
from tabulate import tabulate
from typing import Any, TYPE_CHECKING

from . import exceptions
from .pieces import Bishop, King, Knight, Pawn, Piece, Queen, Rook

if TYPE_CHECKING:
    from .movements import Movements


class Board():

    def __init__(self, FEN: str = ''):
        self._reset()
        if FEN:
            self.load_fen(FEN)

    def _reset(self):
        self.castle_rights: str = 'KQkq'
        self.ep_square: str = '-'
        self.fen_fullmove: int = 1
        self.fen_halfmove: int = 0
        self.flipped: bool = False

        self.in_check: bool = False
        self.in_checkmate: bool = False
        self.last_move_text: str = ''

        self.output_white: str = ''
        self.output_black: str = ''

        self.kings: list[Piece] = []
        self.pieces: list[Piece] = []
        self.white_turn: bool = True

        self.ranks = list(range(1, 9))
        self.files = list('abcdefgh')

        self.board: list[list[Any]] = [
            [None] * 8 for _ in range(8)
        ]

    @property
    def is_draw(self) -> bool:
        return self.in_checkmate and not self.in_check

    @property
    def is_stalemate(self) -> bool:
        return self.in_checkmate and not self.in_check and self.fen_halfmove < 100

    @property
    def FEN (self):
        # starting position:
        # rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
        board: Board = copy.deepcopy(self)
        if board.flipped:
            board.flip()
        board.board = list(reversed(board.board))
        
        fen = ''
        n_empty = 0
        for rank in board.board:
            if n_empty:
                fen += str(n_empty)
                n_empty = 0
            if fen:
                fen += '/'
            piece: "None|Piece"
            for piece in rank:
                if not piece:
                    n_empty += 1
                else:
                    if n_empty:
                        fen += str(n_empty)
                        n_empty = 0
                    fen += piece.FEN
        if n_empty:
            fen += str(n_empty)
        
        if board.white_turn:
            fen += ' w'
        else:
            fen += ' b'
        
        # Castling rights
        fen += f' {board.castle_rights}'

        # En Passant Target Square
        fen += f' {board.ep_square}'

        # move counters
        fen += f' {str(board.fen_halfmove)}'
        fen += f' {str(board.fen_fullmove)}'

        return(fen)


    def flip (self):
        board = []
        for rank in self.board:
            board.append(list(reversed(rank)))
        self.board = list(reversed(board))

        self.ranks = list(reversed(self.ranks))
        self.files = list(reversed(self.files))

        self.flipped = not self.flipped


    def king_in_check (self, white: bool) -> bool:
        own_king = None
        for king in self.kings:
            if king.white == white:
                own_king = king
                break
        if own_king is None:
            return(False)

        for piece in self.pieces:
            moves = []
            if piece.white == white or piece.captured:
                continue
            strategy: Movements
            for strategy in piece.move_strategies:
                moves.extend(strategy.legal_moves(self, piece.location, piece.white))
            if own_king.location in moves:
                return(True)
        
        return(False)
    

    def king_in_checkmate (self, white: bool) -> bool:
        for piece in self.pieces:
            if piece.white != white or piece.captured:
                continue
            moves = self.legal_moves(piece)
            moves = self.validate_legal_moves(piece, moves)
            if len(moves):
                return(False)
        return(True)
    

    def legal_moves(self, piece: "Piece") -> list[str]:
        moves = []
        strategy: Movements
        for strategy in piece.move_strategies:
            moves.extend(strategy.legal_moves(self, piece.location, piece.white))
        
        return(moves)
    

    def load_fen (self, FEN: str):
        # starting position:
        # rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
        self._reset()
        numbers = ''.join([str(_) for _ in range(1, 9)])
        map_fen = {
            'r':    Rook,
            'n':    Knight,
            'b':    Bishop,
            'q':    Queen,
            'k':    King,
            'p':    Pawn,
        }

        elements = FEN.strip().split(' ')
        if len(elements) != 6:
            raise exceptions.InvalidFEN('incorrect number of elements in FEN')

        pieces, turn, castle_rights, ep_space, halfmoves, fullmoves = elements

        if turn.lower() not in ('w', 'b'):
            raise exceptions.InvalidFEN(f'Invalid active color in FEN: {turn}')

        if castle_rights != '-' and (not castle_rights or any(c not in 'KQkq' for c in castle_rights)):
            raise exceptions.InvalidFEN(f'Invalid castling rights in FEN: {castle_rights}')
        self.castle_rights = castle_rights

        if ep_space != '-':
            try:
                self.location2posidx(ep_space)
            except exceptions.InvalidMoveError as exc:
                raise exceptions.InvalidFEN(f'Invalid en passant square in FEN: {ep_space}') from exc
            self.ep_square = ep_space.lower()
        else:
            self.ep_square = '-'

        try:
            self.fen_halfmove = int(halfmoves)
            self.fen_fullmove = int(fullmoves)
        except ValueError as exc:
            raise exceptions.InvalidFEN('Invalid move counters in FEN') from exc
        if self.fen_halfmove < 0 or self.fen_fullmove < 1:
            raise exceptions.InvalidFEN('Move counters out of range in FEN')

        i_rank = 7
        i_file = 0

        ranks = pieces.split('/')
        if len(ranks) != 8:
            raise exceptions.InvalidFEN('FEN must contain exactly 8 ranks')
        for rank in ranks:
            if i_rank < 0:
                raise exceptions.InvalidFEN('Too many ranks in FEN')
            i_file = 0
            for c in rank:
                if i_file >= 8:
                    raise exceptions.InvalidFEN('Too many pieces in FEN rank')
                
                if c in numbers:
                    i_file += int(c)
                elif c.lower() in map_fen:
                    self.place(map_fen[c.lower()](white=c.isupper()), self.posidx2location((i_rank, i_file)))
                    i_file += 1
                else:
                    raise exceptions.InvalidFEN(f'Unknown FEN token: {c}')
            if i_file != 8:
                raise exceptions.InvalidFEN('Incomplete rank in FEN')
            i_rank -= 1

        if not any(k.white for k in self.kings) or not any(not k.white for k in self.kings):
            raise exceptions.InvalidFEN('FEN must include both White and Black kings')

        self.white_turn = (turn.lower() == 'w')
        self.in_check = self.king_in_check(self.white_turn)
        self.in_checkmate = self.king_in_checkmate(self.white_turn)
        if not self.white_turn:
            self.flip()
        

    def location2posidx (self, location: str) -> tuple[int, int]:
        if not isinstance(location, str) or len(location) != 2:
            raise exceptions.InvalidMoveError(f'Invalid board location: {location}')
        location = location.lower()
        file = location[0]
        if not location[1].isdigit():
            raise exceptions.InvalidMoveError(f'Invalid board location: {location}')
        rank = int(location[1])
        if file not in self.files or rank not in self.ranks:
            raise exceptions.InvalidMoveError(f'Invalid board location: {location}')

        return(
            (
                self.ranks.index(rank),
                self.files.index(file)
            )
        )


    def move (
        self,
        piece: "Piece|str",
        location: str,
        promotion: str = '',
        scenario: bool = False,
    ) -> "None|Piece":  # pyright: ignore[reportRedeclaration]

        # validate & normalize destination
        self.location2posidx(location)
        location = location.lower()

        promo_map = {
            'q': Queen,
            'r': Rook,
            'b': Bishop,
            'n': Knight,
        }
        promotion = promotion.lower() if promotion else ''
        if promotion and promotion not in promo_map:
            raise(exceptions.InvalidMoveError(f'Invalid promotion piece: {promotion}'))

        # get piece at location
        if isinstance(piece, str):
            rank, file = self.location2posidx(piece)
            piece: Piece = self.board[rank][file]
            if not piece:
                raise(exceptions.InvalidMoveError('No piece at specified location'))

        # game over?
        if self.in_checkmate and not scenario:
            raise(exceptions.NotYourMoveError('The game has ended'))

        # correct player's turn?
        if piece.white != self.white_turn and not scenario:
            raise(exceptions.NotYourMoveError(f"It is not {piece.color}'s turn"))

        # get all legal moves for piece
        moves = self.legal_moves(piece)
        if not scenario:
            # Filter out moves that break rules (putting youself in check, etc)
            moves = self.validate_legal_moves(piece, moves)

        # requested move is not legal
        if location not in moves:
            raise(exceptions.InvalidMoveError('Illegal move for piece'))

        is_promotion = (piece.name == 'Pawn' and location[1] in ('1', '8'))
        if promotion and not is_promotion:
            raise(exceptions.InvalidMoveError('Promotion is only valid when a pawn reaches the last rank'))

        self.last_move_text = f'{piece.color} {piece.name} {str(piece)} to {location}'

        # used for castling
        def move_rook(origin: str, destination: str):
            rank, file = self.location2posidx(origin)
            rook: Piece = self.board[rank][file]
            self.board[rank][file] = None
            rank, file = self.location2posidx(destination)
            self.board[rank][file] = rook
            rook.location = destination

        castled = False
        if piece.name == 'King':
            if piece.white:
                self.castle_rights = self.castle_rights.replace('K', '')
                self.castle_rights = self.castle_rights.replace('Q', '')
                if piece.location == 'e1':
                    if location == 'c1':
                        castled = True
                        move_rook('a1', 'd1')
                    elif location == 'g1':
                        castled = True
                        move_rook('h1', 'f1')
            else:
                self.castle_rights = self.castle_rights.replace('k', '')
                self.castle_rights = self.castle_rights.replace('q', '')
                if piece.location == 'e8':
                    if location == 'c8':
                        castled = True
                        move_rook('a8', 'd8')
                    elif location == 'g8':
                        castled = True
                        move_rook('h8', 'f8')
        
        if castled:
            self.last_move_text += ' (Castled)'

        o_rank, o_file = self.location2posidx(piece.location)
        self.board[o_rank][o_file] = None

        d_rank, d_file = self.location2posidx(location)
        captured: Piece = self.board[d_rank][d_file]
        ep_captured = False
        if piece.name == 'Pawn' and location == self.ep_square and captured is None:
            captured = self.board[o_rank][d_file]
            self.board[o_rank][d_file] = None
            ep_captured = captured is not None
        self.board[d_rank][d_file] = piece

        ep = False
        if piece.name == 'Pawn':
            if abs(d_rank - o_rank) == 2:
                ep = True
                if o_rank == 1:
                    self.ep_square = self.posidx2location((2, o_file))
                elif o_rank == 6:
                    self.ep_square = self.posidx2location((5, o_file))
        
        if not ep:
            self.ep_square = '-'

        if piece.name == 'Pawn' or captured:
            self.fen_halfmove = 0
        else:
            self.fen_halfmove += 1

        if not self.white_turn:
            self.fen_fullmove += 1
        
        cr_update = []
        if piece.name == "Rook":
            cr_update.append(piece)
        if captured and captured.name == "Rook":
            cr_update.append(captured)
        p: Piece
        for p in cr_update:
            if p.white:
                if p.location == 'h1':
                    self.castle_rights = self.castle_rights.replace('K', '')
                elif p.location == 'a1':
                    self.castle_rights = self.castle_rights.replace('Q', '')
            else:
                if p.location == 'h8':
                    self.castle_rights = self.castle_rights.replace('k', '')
                elif p.location == 'a8':
                    self.castle_rights = self.castle_rights.replace('q', '')
            
        if not self.castle_rights:
            self.castle_rights = '-'

        if captured:
            captured.captured = True
            captured.location = ''
        
        piece.location = location

        if is_promotion:
            promo_code = promotion or 'q'
            promoted = promo_map[promo_code](white=piece.white)
            promoted.location = location
            self.board[d_rank][d_file] = promoted
            idx = self.pieces.index(piece)
            self.pieces[idx] = promoted
            self.pieces.sort(key=lambda x: x.points)
            self.last_move_text += f' (Promoted to {promoted.name})'

        self.white_turn = not self.white_turn
        self.in_check = self.king_in_check(self.white_turn)
        if not scenario:
            self.in_checkmate = self.king_in_checkmate(self.white_turn)
            if self.fen_halfmove == 100 and not self.in_checkmate:
                # Draw -- a final checkmate on the last move takes precedence, however
                self.in_check = False
                self.in_checkmate = True

        if captured:
            ep_suffix = ' (En Passant)' if ep_captured else ''
            self.last_move_text += f' - {str(captured)} {captured.name} captured{ep_suffix}'

        if not scenario:
            self.flip()
            # print(self)
        
        captured_white = [ _ for _ in self.pieces if _.captured and _.white ]
        output_white = ''
        if captured_white:
            points_white = sum([ _.points for _ in captured_white ])
            icons_white = ''.join([ str(_) for _ in captured_white ])
            output_white = f'{icons_white}: {points_white} points'
        
        captured_black = [ _ for _ in self.pieces if _.captured and not _.white ]
        output_black = ''
        if captured_black:
            points_black = sum([ _.points for _ in captured_black ])
            icons_black = ''.join([ str(_) for _ in captured_black ])
            output_black = f'{icons_black}: {points_black} points'

        self.output_white = output_white
        self.output_black = output_black

        return(captured)


    def place (self, piece: "Piece", location: str):
        location = location.lower()
        rank, file = self.location2posidx(location)
        self.board[rank][file] = piece
        piece.location = location

        if piece.name == 'King':
            self.kings.append(piece)
        
        self.pieces.append(piece)
        self.pieces.sort(key=lambda x: x.points)


    def posidx2location (self, posidx: tuple[int, int]) -> str:
        rank, file = posidx
        return(f'{self.files[file]}{str(self.ranks[rank])}')
    

    def render (self, highlight=None):
        if highlight:
            scenario = copy.deepcopy(self)
            if isinstance(highlight, str):
                rank, file = scenario.location2posidx(highlight)
                piece = scenario.board[rank][file]
                if piece:
                    highlight = scenario.legal_moves(piece)
                    highlight = scenario.validate_legal_moves(piece, highlight)
                else:
                    highlight = []
            for location in highlight:
                rank, file = scenario.location2posidx(location)
                space = scenario.board[rank][file]
                if space:
                    scenario.board[rank][file] = 'x' + str(space) + 'x'
                else:
                    scenario.board[rank][file] = '.'
            board = scenario.board
        else:
            board = self.board

        to_render = reversed(board)

        table = tabulate(
            to_render,
            headers=self.files,
            showindex=reversed(self.ranks),
            stralign='center',
            tablefmt='mixed_grid',
        )
        
        result = ''

        if self.white_turn:
            result += '\nWhite to move'
        else:
            result += '\nBlack to move'

        if self.last_move_text:
            result += f'\nLast move: {self.last_move_text}'

        output_white = self.output_white
        output_black = self.output_black

        if self.white_turn:
            if self.in_checkmate:
                if self.in_check:
                    pad = max(1, 36 - len(output_black))
                    output_black += ' ' * pad
                    output_black += '*** CHECKMATE ***'
                else:
                    pad = max(1, 41 - len(output_black))
                    output_black += ' ' * pad
                    output_black += '*** DRAW ***'
            elif self.in_check:
                pad = max(1, 44 - len(output_black))
                output_black += ' ' * pad
                output_black += '* CHECK *'
        else:
            if self.in_checkmate:
                if self.in_check:
                    pad = max(1, 36 - len(output_white))
                    output_white += ' ' * pad
                    output_white += '*** CHECKMATE ***'
                else:
                    pad = max(1, 41 - len(output_white))
                    output_white += ' ' * pad
                    output_white += '*** DRAW ***'
            elif self.in_check:
                pad = max(1, 44 - len(output_white))
                output_white += ' ' * pad
                output_white += '* CHECK *'

        if self.flipped:
            header = output_black
            footer = output_white
        else:
            header = output_white
            footer = output_black

        if header:
            result += f'\n\n{header}'

        result += f'\n{table}'

        if footer:
            result += f'\n{footer}'

        result += f'\n\nFEN: {self.FEN}'

        return(result)
    

    def validate_legal_moves(self, piece: "Piece", moves: list[str]) -> list[str]:

        bad_moves = []
        for location in moves:
            # for each potentially legal move, create a scenario for that move and 
            # evaluate the legal moves for all enemy pieces to see if it would put
            # the friendly king in check
            scenario = copy.deepcopy(self)
            rank, file = scenario.location2posidx(piece.location)
            s_piece = scenario.board[rank][file]

            scenario.move(s_piece, location, scenario=True)

            if scenario.king_in_check(piece.white):
                bad_moves.append(location)

        for _ in bad_moves:
            moves.remove(_)
        
        # kings cannot move thru a check to castle
        # check squares in the king's path for threat
        if piece.name == 'King':
            king_checked = self.king_in_check(piece.white)
            if piece.location == 'e1':
                if 'c1' in moves:
                    if 'd1' not in moves or king_checked:
                        moves.remove('c1')
                if 'g1' in moves:
                    if 'f1' not in moves or king_checked:
                        moves.remove('g1')
            elif piece.location == 'e8':
                if 'c8' in moves:
                    if 'd8' not in moves or king_checked:
                        moves.remove('c8')
                if 'g8' in moves:
                    if 'f8' not in moves or king_checked:
                        moves.remove('g8')

        return(moves)


    def __str__(self):
        return(self.render())        

