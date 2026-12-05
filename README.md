# mdg-chess

A Python chess engine and Unicode terminal board renderer with full rule validation and FEN support.

## Features

- **Complete chess rules**
  - Legal move generation for all six piece types via composable movement strategies (`Straight`, `Diagonal`, `Horsey`, `Pawn`, `Castles`)
  - Full self-check prevention, including pinned pieces and horizontal-rank en passant pin detection
  - Kingside and queenside castling for both sides (validates castling rights, unobstructed path, friendly rook presence, and ensures the king does not start in, pass through, or land in check)
  - En passant captures and target-square tracking
  - Pawn promotion (`q`, `r`, `b`, `n`, defaulting to Queen when omitted)
  - Check, checkmate, stalemate, and 50-move rule draw detection
  - Strict turn enforcement and automatic game lock after checkmate or draw
- **FEN import and export**
  - Load any 6-field FEN string with `Board(FEN=...)` or `board.load_fen(fen)` with validation
  - Export the current position at any time via `board.FEN`
- **Terminal rendering**
  - Renders Unicode chess pieces in a `tabulate` grid with `print(board)` or `board.render()`
  - Automatically flips the board perspective to the side to move after each turn (or manually with `board.flip()`)
  - Optional legal-move highlighting via `board.render(highlight="e2")` (`.` for empty squares, `x<piece>x` for captures)
  - Displays side to move, last move summary, captured pieces with material totals, check/checkmate/draw banners, and current FEN

## Installation

Requires Python 3.12+ (tested on Python 3.12 in CI).

```bash
git clone https://github.com/geomat0101/chess.git
cd chess
pip install -e .
```

To also install IPython and the exact pinned environment used for interactive sessions:

```bash
pip install -r requirements.txt
```

## Quick Start

Run the included starter script to display the initial board:

```bash
python chess.py
```

Or use `Board` directly in Python:

```python
from mdg_chess.board import Board

START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

board = Board(FEN=START_FEN)
print(board)

# Inspect legal destinations for a piece on the board
print(board.render(highlight="e2"))

# Make moves using algebraic square coordinates (case-insensitive)
board.move("e2", "e4")
board.move("e7", "e5")
board.move("g1", "f3")

print(board)
print(board.FEN)
```

### Pawn Promotion

When a pawn reaches the last rank, pass `promotion` (`"q"`, `"r"`, `"b"`, or `"n"`, case-insensitive). If omitted, promotion defaults to a Queen:

```python
board = Board(FEN="4k3/P7/8/8/8/8/8/4K3 w - - 0 1")
board.move("a7", "a8", promotion="n")  # Underpromote to a Knight
```

### Checking Game State & Captures

`board.move(...)` returns the captured `Piece` instance (or `None` if no piece was captured):

```python
captured = board.move("c4", "d5")
if captured:
    print(f"Captured {captured.color} {captured.name} ({captured.points} pts)")

print({
    "white_turn": board.white_turn,
    "in_check": board.in_check,
    "in_checkmate": board.in_checkmate,
    "is_draw": board.is_draw,
    "is_stalemate": board.is_stalemate,
    "castle_rights": board.castle_rights,
    "ep_square": board.ep_square,
    "last_move": board.last_move_text,
})
```

### Handling Exceptions

All library exceptions inherit from `mdg_chess.exceptions.ChessError`:

| Exception | Raised when |
| --- | --- |
| `InvalidFEN` | A FEN string has invalid syntax, counts, tokens, or is missing a king (also inherits from `ValueError`). |
| `InvalidMoveError` | A square coordinate is invalid, the origin square is empty, a move is illegal, or an invalid promotion is requested. |
| `NotYourMoveError` | Attempting to move the opponent's piece or making a move after the game has ended. |

## Architecture & Project Layout

```text
.
├── chess.py                  # Minimal script that initializes and prints a starting board
├── mdg_chess/
│   ├── board.py              # Board state, FEN parsing/serialization, move validation, and rendering
│   ├── pieces.py             # Piece hierarchy (King, Queen, Rook, Bishop, Knight, Pawn) and Unicode symbols
│   ├── movements.py          # Movement strategy classes (Straight, Diagonal, Horsey, Pawn, Castles)
│   └── exceptions.py         # Custom ChessError exception hierarchy
├── tests/
│   └── test_chess.py         # Unit test suite covering FEN, rules, special moves, endgames, and rendering
├── pyproject.toml            # Package metadata (mdg-chess)
├── requirements.txt          # Pinned development/interactive dependencies
└── .github/workflows/ci.yml  # GitHub Actions CI (unittest, coverage, flake8)
```

### Key `Board` Methods & Properties

- `Board(FEN: str = "")` — Creates an empty board, or loads a position when `FEN` is provided.
- `board.load_fen(FEN: str)` — Resets the board and loads a 6-field FEN string.
- `board.FEN` — Property returning the canonical 6-field FEN string for the current position.
- `board.move(piece, location, promotion="", scenario=False)` — Validates and executes a move (accepts a square string like `"e2"` or a `Piece` object) and returns the captured `Piece` or `None`.
- `board.legal_moves(piece)` / `board.validate_legal_moves(piece, moves)` — Generates pseudo-legal moves for a piece and filters out moves that leave or move the king into check.
- `board.place(piece, location)` — Places a `Piece` instance on an arbitrary square.
- `board.flip()` — Flips the board perspective between White and Black.
- `board.render(highlight=None)` — Returns the formatted Unicode board string; `highlight` accepts a square string (highlighting that piece's legal moves) or a list of squares.
- `board.is_draw` / `board.is_stalemate` — Read-only properties indicating draw conditions (stalemate or 50-move rule).

## Development & Testing

Install the package alongside `coverage` and `flake8`, then run the same checks used in CI:

```bash
pip install -e . coverage flake8
coverage run --source=mdg_chess -m unittest discover -s tests -v
coverage report -m
flake8 --select=E9,F63,F7,F82 mdg_chess/
flake8 --max-line-length=120 tests/
```
