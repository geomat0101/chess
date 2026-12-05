"""Unit tests for the mdg_chess engine."""

import unittest

from mdg_chess.board import Board
from mdg_chess.exceptions import InvalidFEN, InvalidMoveError, NotYourMoveError
from mdg_chess.pieces import Bishop, King, Knight, Pawn, Queen, Rook

START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"


class TestFENAndCoordinates(unittest.TestCase):
    def test_start_fen_round_trip(self):
        board = Board(FEN=START_FEN)
        self.assertEqual(board.FEN, START_FEN)
        self.assertTrue(board.white_turn)
        self.assertFalse(board.flipped)
        self.assertFalse(board.in_check)
        self.assertFalse(board.in_checkmate)
        self.assertFalse(board.is_draw)
        self.assertFalse(board.is_stalemate)

    def test_load_fen_preserves_en_passant_and_black_turn_flip(self):
        fen = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
        board = Board(FEN=fen)
        self.assertFalse(board.white_turn)
        self.assertTrue(board.flipped)
        self.assertEqual(board.ep_square, "e3")
        self.assertEqual(board.FEN, fen)

    def test_load_fen_resets_previous_board_state(self):
        board = Board(FEN=START_FEN)
        board.move("e2", "e4")
        board.load_fen("4k3/8/8/8/8/8/8/4K3 w - - 0 1")
        self.assertEqual(len(board.pieces), 2)
        self.assertEqual(len(board.kings), 2)
        self.assertEqual(board.FEN, "4k3/8/8/8/8/8/8/4K3 w - - 0 1")

    def test_invalid_fens_raise_invalid_fen(self):
        bad_fens = [
            "too few fields",
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP w KQkq - 0 1",  # 7 ranks
            "rnbqkbnr/pppppppp/8/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",  # 9 ranks
            "rnbqkbnr/ppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",  # rank len 7
            "rnbqkbnrr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",  # rank len 9
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPX/RNBQKBNR w KQkq - 0 1",  # unknown token
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR x KQkq - 0 1",  # bad turn
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w Z - 0 1",  # bad castle
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq z9 0 1",  # bad ep
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - x 1",  # bad halfmove
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - -1 1",  # neg halfmove
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 0",  # fullmove < 1
            "8/8/8/8/8/8/8/4K3 w - - 0 1",  # missing black king
            "4k3/8/8/8/8/8/8/8 w - - 0 1",  # missing white king
        ]
        for fen in bad_fens:
            with self.subTest(fen=fen):
                with self.assertRaises(InvalidFEN):
                    Board(FEN=fen)

    def test_invalid_locations_raise_invalid_move_error(self):
        board = Board(FEN=START_FEN)
        for bad in ("z9", "a9", "e0", "xx", "e", "e24"):
            with self.subTest(bad=bad):
                with self.assertRaises(InvalidMoveError):
                    board.location2posidx(bad)
        with self.assertRaises(InvalidMoveError):
            board.move("e2", "z9")
        with self.assertRaises(InvalidMoveError):
            board.move("e4", "e5")  # empty origin square

    def test_case_insensitive_move_and_turn_enforcement(self):
        board = Board(FEN=START_FEN)
        board.move("E2", "E4")
        self.assertEqual(board.ep_square, "e3")
        with self.assertRaises(NotYourMoveError):
            board.move("d2", "d4")
        board.move("D7", "D5")
        self.assertEqual(board.fen_fullmove, 2)


class TestPieceMovementsAndRules(unittest.TestCase):
    def test_piece_unicode_and_fen_codes(self):
        pieces = [King(True), Queen(True), Rook(True), Bishop(True), Knight(True), Pawn(True)]
        self.assertEqual([p.FEN for p in pieces], ["K", "Q", "R", "B", "N", "P"])
        self.assertEqual([p.color for p in pieces], ["White"] * 6)
        self.assertEqual(Knight(False).FEN, "n")
        self.assertEqual(Knight(False).color, "Black")
        for p in pieces:
            self.assertEqual(len(str(p)), 1)

    def test_sliding_knight_and_king_moves_and_captures(self):
        board = Board(FEN="4k3/8/8/3n4/2B5/8/8/R3K2Q w Q - 0 1")
        # Knight on d5 has 8 moves
        n_rank, n_file = board.location2posidx("d5")
        knight = board.board[n_rank][n_file]
        self.assertEqual(
            set(board.legal_moves(knight)),
            {"b4", "b6", "c3", "c7", "e3", "e7", "f4", "f6"},
        )
        # Bishop captures knight on d5
        captured = board.move("c4", "d5")
        self.assertIsInstance(captured, Knight)
        self.assertTrue(captured.captured)
        self.assertIn("Knight captured", board.last_move_text)
        self.assertIn("3 points", board.output_black)
        self.assertEqual(board.fen_halfmove, 0)

    def test_en_passant_white_and_black(self):
        # White captures Black's pawn en passant on d6
        board = Board(FEN=START_FEN)
        board.move("e2", "e4")
        board.move("a7", "a6")
        board.move("e4", "e5")
        board.move("d7", "d5")
        self.assertEqual(board.ep_square, "d6")

        captured = board.move("e5", "d6")
        self.assertIsInstance(captured, Pawn)
        self.assertFalse(captured.white)
        self.assertTrue(captured.captured)
        self.assertIn("(En Passant)", board.last_move_text)
        self.assertEqual(board.ep_square, "-")
        # Verify d5 is now empty and white pawn sits on d6
        r_d5, f_d5 = board.location2posidx("d5")
        r_d6, f_d6 = board.location2posidx("d6")
        self.assertIsNone(board.board[r_d5][f_d5])
        self.assertIsInstance(board.board[r_d6][f_d6], Pawn)
        self.assertTrue(board.board[r_d6][f_d6].white)

        # Black captures White's pawn en passant on f3 from loaded FEN
        ep_black_fen = "4k3/8/8/8/4pP2/8/8/4K3 b - f3 0 1"
        b2 = Board(FEN=ep_black_fen)
        captured_w = b2.move("e4", "f3")
        self.assertIsInstance(captured_w, Pawn)
        self.assertTrue(captured_w.white)
        r_f4, f_f4 = b2.location2posidx("f4")
        self.assertIsNone(b2.board[r_f4][f_f4])
        self.assertIn("1 points", b2.output_white)

    def test_en_passant_disallowed_when_exposing_horizontal_rank_check(self):
        # White king on a5, white pawn on d5, black pawn on e5 (just moved e7-e5), black rook on h5
        # Capturing d5xe6 removes both d5 and e5, exposing king on a5 to rook on h5!
        fen = "4k3/8/8/K2Pp2r/8/8/8/8 w - e6 0 1"
        board = Board(FEN=fen)
        with self.assertRaises(InvalidMoveError):
            board.move("d5", "e6")

    def test_pawn_promotion_default_explicit_and_capture(self):
        # Default promotion -> Queen
        board = Board(FEN="4k3/P7/8/8/8/8/8/4K3 w - - 0 1")
        board.move("a7", "a8")
        r, f = board.location2posidx("a8")
        self.assertIsInstance(board.board[r][f], Queen)
        self.assertTrue(board.board[r][f].white)
        self.assertIn("(Promoted to Queen)", board.last_move_text)
        self.assertTrue(board.in_check)  # Queen on a8 checks black king on e8!

        # Underpromotion to Knight with capture
        board2 = Board(FEN="1r2k3/P7/8/8/8/8/8/4K3 w - - 0 1")
        captured = board2.move("a7", "b8", promotion="n")
        self.assertIsInstance(captured, Rook)
        r2, f2 = board2.location2posidx("b8")
        self.assertIsInstance(board2.board[r2][f2], Knight)
        self.assertIn("(Promoted to Knight)", board2.last_move_text)

        # Black promotion to Rook
        board3 = Board(FEN="4k3/8/8/8/8/8/7p/4K3 b - - 0 1")
        board3.move("h2", "h1", promotion="R")
        r3, f3 = board3.location2posidx("h1")
        self.assertIsInstance(board3.board[r3][f3], Rook)
        self.assertFalse(board3.board[r3][f3].white)
        self.assertTrue(board3.in_check)

        # Invalid promotion piece or promotion on non-last rank rejected
        board4 = Board(FEN=START_FEN)
        with self.assertRaises(InvalidMoveError):
            board4.move("e2", "e4", promotion="q")
        with self.assertRaises(InvalidMoveError):
            board4.move("e2", "e4", promotion="k")


class TestCastlingAndEndgames(unittest.TestCase):
    def test_castling_kingside_and_queenside_both_colors(self):
        fen = "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1"
        b1 = Board(FEN=fen)
        b1.move("e1", "g1")
        self.assertIn("(Castled)", b1.last_move_text)
        self.assertEqual(b1.castle_rights, "kq")
        rf1, ff1 = b1.location2posidx("f1")
        self.assertIsInstance(b1.board[rf1][ff1], Rook)

        b1.move("e8", "c8")
        self.assertIn("(Castled)", b1.last_move_text)
        self.assertEqual(b1.castle_rights, "-")
        rd8, fd8 = b1.location2posidx("d8")
        self.assertIsInstance(b1.board[rd8][fd8], Rook)

        # White queenside & Black kingside
        b2 = Board(FEN=fen)
        b2.move("e1", "c1")
        rd1, fd1 = b2.location2posidx("d1")
        self.assertIsInstance(b2.board[rd1][fd1], Rook)
        b2.move("e8", "g8")
        rf8, ff8 = b2.location2posidx("f8")
        self.assertIsInstance(b2.board[rf8][ff8], Rook)

    def test_castling_blocked_by_check_through_check_enemy_rook_or_rook_capture(self):
        # Cannot castle through attacked f1 square
        b_thru = Board(FEN="4k2r/5r2/8/8/8/8/8/R3K2R w KQ - 0 1")
        with self.assertRaises(InvalidMoveError):
            b_thru.move("e1", "g1")

        # Cannot castle while in check
        b_chk = Board(FEN="4k3/4r3/8/8/8/8/8/R3K2R w KQ - 0 1")
        with self.assertRaises(InvalidMoveError):
            b_chk.move("e1", "g1")
        with self.assertRaises(InvalidMoveError):
            b_chk.move("e1", "c1")

        # Cannot castle with enemy rook sitting on h1 even if FEN lists K
        b_enemy_rook = Board(FEN="4k3/8/8/8/8/8/8/4K2r w K - 0 1")
        with self.assertRaises(InvalidMoveError):
            b_enemy_rook.move("e1", "g1")

        # Moving a rook or capturing a rook strips only that side's castling right
        b_rook = Board(FEN="r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        b_rook.move("h1", "h2")
        self.assertEqual(b_rook.castle_rights, "Qkq")
        b_rook.move("a8", "a1")  # captures White's a1 rook and moves Black's a8 rook
        self.assertEqual(b_rook.castle_rights, "k")

    def test_fools_mate_checkmate_and_post_game_lock(self):
        board = Board(FEN=START_FEN)
        board.move("f2", "f3")
        board.move("e7", "e5")
        board.move("g2", "g4")
        board.move("d8", "h4")

        self.assertTrue(board.in_check)
        self.assertTrue(board.in_checkmate)
        self.assertFalse(board.is_draw)
        self.assertIn("*** CHECKMATE ***", str(board))

        with self.assertRaises(NotYourMoveError):
            board.move("a2", "a3")

    def test_stalemate_and_fifty_move_rule_draw(self):
        # Black king on h8, white queen on f7, white king on g6 -> stalemate for black
        board = Board(FEN="7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
        self.assertFalse(board.in_check)
        self.assertTrue(board.in_checkmate)
        self.assertTrue(board.is_draw)
        self.assertTrue(board.is_stalemate)
        self.assertIn("*** DRAW ***", board.render())

        # 50-move rule (halfmove hits 100 without checkmate)
        b50 = Board(FEN="4k3/8/8/8/8/8/8/4K2R w - - 99 60")
        b50.move("h1", "h2")
        self.assertEqual(b50.fen_halfmove, 100)
        self.assertTrue(b50.in_checkmate)
        self.assertTrue(b50.is_draw)
        self.assertFalse(b50.is_stalemate)

    def test_render_highlight_and_long_captured_padding(self):
        board = Board(FEN=START_FEN)
        rendered = board.render(highlight="e2")
        self.assertIn(".", rendered)
        # Highlighting empty square produces clean render
        self.assertIn("FEN:", board.render(highlight="e4"))

        # Force long captured output + check banner to ensure safe spacing
        board_chk = Board(FEN="4k3/4R3/8/8/8/8/8/4K3 b - - 0 1")
        board_chk.output_white = "x" * 50
        out = board_chk.render()
        self.assertIn("x" * 50 + " * CHECK *", out)

    def test_king_in_check_with_no_kings_on_empty_board(self):
        empty = Board()
        self.assertFalse(empty.king_in_check(True))
        self.assertFalse(empty.king_in_check(False))


if __name__ == "__main__":
    unittest.main()
