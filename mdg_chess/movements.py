
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .pieces import Piece
    from .board import Board


class Movements (ABC):

    def __init__(self, range: int = 8) -> None:
        super().__init__()
        self.range = range


    @abstractmethod
    def legal_moves (self, board: "Board", location: str, white: bool) -> list[str]:
        ...


    def check_destination (self, board: "Board", d_tuple: tuple[int, int], white: bool) -> tuple[bool, bool]:
        add_location = False
        keep_going = True

        rank, file = d_tuple
        d_piece: Piece = board.board[rank][file]
        if not d_piece:
            add_location = True
        else:
            if d_piece.white != white:
                add_location = True
            keep_going = False
        
        return((add_location, keep_going))


class Castles (Movements):

    def legal_moves(self, board: "Board", location: str, white: bool) -> list[str]:
        # rules regarding permanent loss of castling rights and basic movement rules are handled here
        # rules regarding temporary loss due to positional considerations are handled in the board class

        moves: list[str] = []

        if white and location.upper() == 'E1':
            if 'K' in board.castle_rights:
                rank, file = board.location2posidx('F1')
                f_piece = board.board[rank][file]
                rank, file = board.location2posidx('G1')
                g_piece = board.board[rank][file]
                rank, file = board.location2posidx('H1')
                h_piece = board.board[rank][file]
                if (
                        not f_piece and not g_piece and
                        h_piece and h_piece.name == 'Rook' and h_piece.white == white
                ):
                    moves.append('g1')

            if 'Q' in board.castle_rights:
                rank, file = board.location2posidx('D1')
                d_piece = board.board[rank][file]
                rank, file = board.location2posidx('C1')
                c_piece = board.board[rank][file]
                rank, file = board.location2posidx('B1')
                b_piece = board.board[rank][file]
                rank, file = board.location2posidx('A1')
                a_piece = board.board[rank][file]
                if (
                        not d_piece and not c_piece and not b_piece and
                        a_piece and a_piece.name == 'Rook' and a_piece.white == white
                ):
                    moves.append('c1')

        if not white and location.upper() == 'E8':
            if 'k' in board.castle_rights:
                rank, file = board.location2posidx('F8')
                f_piece = board.board[rank][file]
                rank, file = board.location2posidx('G8')
                g_piece = board.board[rank][file]
                rank, file = board.location2posidx('H8')
                h_piece = board.board[rank][file]
                if (
                        not f_piece and not g_piece and
                        h_piece and h_piece.name == 'Rook' and h_piece.white == white
                ):
                    moves.append('g8')

            if 'q' in board.castle_rights:
                rank, file = board.location2posidx('D8')
                d_piece = board.board[rank][file]
                rank, file = board.location2posidx('C8')
                c_piece = board.board[rank][file]
                rank, file = board.location2posidx('B8')
                b_piece = board.board[rank][file]
                rank, file = board.location2posidx('A8')
                a_piece = board.board[rank][file]
                if (
                        not d_piece and not c_piece and not b_piece and
                        a_piece and a_piece.name == 'Rook' and a_piece.white == white
                ):
                    moves.append('c8')

        return(moves)


class Diagonal (Movements):

    def legal_moves(self, board: "Board", location: str, white: bool) -> list[str]:

        moves = []

        # posidx is 0-indexed
        i_rank, i_file = board.location2posidx(location)

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_rank_d < 7 and i_file_d < 7 and hops > 0:
            hops -= 1
            i_rank_d += 1
            i_file_d += 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_rank_d < 7 and i_file_d > 0 and hops > 0:
            hops -= 1
            i_rank_d += 1
            i_file_d -= 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_rank_d > 0 and i_file_d < 7 and hops > 0:
            hops -= 1
            i_rank_d -= 1
            i_file_d += 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_rank_d > 0 and i_file_d > 0 and hops > 0:
            hops -= 1
            i_rank_d -= 1
            i_file_d -= 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        return(moves)


class Horsey (Movements):
    def legal_moves(self, board: "Board", location: str, white: bool) -> list[str]:
        moves = []

        # posidx is 0-indexed
        i_rank, i_file = board.location2posidx(location)

        if i_rank <= 5:
            i_rank_d = i_rank + 2

            if i_file >= 1:
                i_file_d = i_file - 1
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))

            if i_file <= 6:
                i_file_d = i_file + 1
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))
        
        if i_rank <= 6:
            i_rank_d = i_rank + 1

            if i_file >= 2:
                i_file_d = i_file - 2
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))
            
            if i_file <= 5:
                i_file_d = i_file + 2
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))

        if i_rank >= 1:
            i_rank_d = i_rank - 1

            if i_file >= 2:
                i_file_d = i_file - 2
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))
            
            if i_file <= 5:
                i_file_d = i_file + 2
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))

        if i_rank >= 2:
            i_rank_d = i_rank - 2

            if i_file >= 1:
                i_file_d = i_file - 1
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))

            if i_file <= 6:
                i_file_d = i_file + 1
                d_tuple = (i_rank_d, i_file_d)
                add_location, _ = self.check_destination(board, d_tuple, white)
                if add_location:
                    moves.append(board.posidx2location(d_tuple))
        
        return(moves)


class Pawn (Movements):
    def legal_moves (self, board: "Board", location: str, white: bool) -> list[str]:
        moves = []

        # posidx is 0-indexed
        i_rank, i_file = board.location2posidx(location)

        ep_pos = None
        if (
                board.ep_square and board.ep_square != '-' and
                ((white and board.ep_square[1] == '6') or (not white and board.ep_square[1] == '3'))
        ):
            ep_pos = board.location2posidx(board.ep_square)

        going_up = True

        if white and board.flipped:
            going_up = False
        
        if not white and not board.flipped:
            going_up = False

        if going_up:
            # color matters for pawns since they can only move "forward"
            if i_rank < 7:
                i_rank_d = i_rank + 1
                i_file_d = i_file

                # check space ahead
                d_tuple = (i_rank_d, i_file_d)
                d_piece = board.board[i_rank_d][i_file_d]
                if d_piece is None:
                    moves.append(board.posidx2location(d_tuple))

                    # check second space on first pawn push
                    if i_rank == 1:
                        d_tuple = (i_rank_d+1, i_file_d)
                        d_piece = board.board[i_rank_d+1][i_file_d]
                        if d_piece is None:
                            moves.append(board.posidx2location(d_tuple))
                        

                if i_file > 0:
                    # check left diagonal
                    i_file_d = i_file - 1
                    d_piece: Piece = board.board[i_rank_d][i_file_d]
                    if d_piece and d_piece.white != white:
                        moves.append(board.posidx2location((i_rank_d, i_file_d)))
                    elif ep_pos == (i_rank_d, i_file_d):
                        adj = board.board[i_rank][i_file_d]
                        if adj and adj.name == 'Pawn' and adj.white != white:
                            moves.append(board.ep_square.lower())

                if i_file < 7:
                    # check right diagonal
                    i_file_d = i_file + 1
                    d_piece = board.board[i_rank_d][i_file_d]
                    if d_piece and d_piece.white != white:
                        moves.append(board.posidx2location((i_rank_d, i_file_d)))
                    elif ep_pos == (i_rank_d, i_file_d):
                        adj = board.board[i_rank][i_file_d]
                        if adj and adj.name == 'Pawn' and adj.white != white:
                            moves.append(board.ep_square.lower())
        else:
            if i_rank > 0:
                i_rank_d = i_rank - 1
                i_file_d = i_file

                # check space ahead
                d_tuple = (i_rank_d, i_file_d)
                d_piece = board.board[i_rank_d][i_file_d]
                if d_piece is None:
                    moves.append(board.posidx2location(d_tuple))

                    # check second space on first pawn push
                    if i_rank == 6:
                        d_tuple = (i_rank_d-1, i_file_d)
                        d_piece = board.board[i_rank_d-1][i_file_d]
                        if d_piece is None:
                            moves.append(board.posidx2location(d_tuple))
                        

                if i_file > 0:
                    # check right diagonal
                    i_file_d = i_file - 1
                    d_piece = board.board[i_rank_d][i_file_d]
                    if d_piece and d_piece.white != white:
                        moves.append(board.posidx2location((i_rank_d, i_file_d)))
                    elif ep_pos == (i_rank_d, i_file_d):
                        adj = board.board[i_rank][i_file_d]
                        if adj and adj.name == 'Pawn' and adj.white != white:
                            moves.append(board.ep_square.lower())

                if i_file < 7:
                    # check left diagonal
                    i_file_d = i_file + 1
                    d_piece = board.board[i_rank_d][i_file_d]
                    if d_piece and d_piece.white != white:
                        moves.append(board.posidx2location((i_rank_d, i_file_d)))
                    elif ep_pos == (i_rank_d, i_file_d):
                        adj = board.board[i_rank][i_file_d]
                        if adj and adj.name == 'Pawn' and adj.white != white:
                            moves.append(board.ep_square.lower())
        
        return(moves)


class Straight (Movements):
    def legal_moves (self, board: "Board", location: str, white: bool) -> list[str]:

        moves = []

        # posidx is 0-indexed
        i_rank, i_file = board.location2posidx(location)

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_rank_d < 7 and hops > 0:
            hops -= 1
            i_rank_d += 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_rank_d > 0 and hops > 0:
            hops -= 1
            i_rank_d -= 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_file_d < 7 and hops > 0:
            hops -= 1
            i_file_d += 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        i_file_d = i_file
        i_rank_d = i_rank
        hops = self.range
        while i_file_d > 0 and hops > 0:
            hops -= 1
            i_file_d -= 1
            d_tuple = (i_rank_d, i_file_d)
            add_location, keep_going = self.check_destination(board, d_tuple, white)
            if add_location:
                moves.append(board.posidx2location(d_tuple))
            if not keep_going:
                break

        return(moves)

