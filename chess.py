#!/bin/env ipython

from mdg_chess.board import Board

if __name__ == '__main__':
    start = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
    b = Board(FEN=start)
    print(b)
