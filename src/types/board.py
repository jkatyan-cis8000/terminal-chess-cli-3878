"""
Board data structures for chess.

This module defines the Board type and related position utilities.
"""

from typing import List, Optional
from dataclasses import dataclass

from src.types.pieces import Position, Piece, Color, PieceType


@dataclass
class Board:
    """8x8 chess board with pieces."""
    squares: List[List[Optional[Piece]]]

    def __init__(self):
        """Initialize empty board."""
        self.squares = [[None for _ in range(8)] for _ in range(8)]

    @classmethod
    def initial(cls) -> 'Board':
        """Create board with starting position."""
        board = cls()
        # Setup pawns
        for file in range(8):
            board.squares[file][1] = Piece(PieceType.PAWN, Color.WHITE)
            board.squares[file][6] = Piece(PieceType.PAWN, Color.BLACK)
        
        # Setup other pieces
        row_white = [Piece(PieceType.ROOK, Color.WHITE),
                     Piece(PieceType.KNIGHT, Color.WHITE),
                     Piece(PieceType.BISHOP, Color.WHITE),
                     Piece(PieceType.QUEEN, Color.WHITE),
                     Piece(PieceType.KING, Color.WHITE),
                     Piece(PieceType.BISHOP, Color.WHITE),
                     Piece(PieceType.KNIGHT, Color.WHITE),
                     Piece(PieceType.ROOK, Color.WHITE)]
        
        row_black = [Piece(PieceType.ROOK, Color.BLACK),
                     Piece(PieceType.KNIGHT, Color.BLACK),
                     Piece(PieceType.BISHOP, Color.BLACK),
                     Piece(PieceType.QUEEN, Color.BLACK),
                     Piece(PieceType.KING, Color.BLACK),
                     Piece(PieceType.BISHOP, Color.BLACK),
                     Piece(PieceType.KNIGHT, Color.BLACK),
                     Piece(PieceType.ROOK, Color.BLACK)]
        
        for file in range(8):
            board.squares[file][0] = row_white[file]
            board.squares[file][7] = row_black[file]
        
        return board

    def get(self, pos: Position) -> Optional[Piece]:
        """Get piece at position."""
        return self.squares[pos.file][pos.rank]

    def set(self, pos: Position, piece: Optional[Piece]) -> None:
        """Set piece at position."""
        self.squares[pos.file][pos.rank] = piece

    def copy(self) -> 'Board':
        """Create a deep copy of the board."""
        new_board = Board()
        for file in range(8):
            for rank in range(8):
                piece = self.squares[file][rank]
                if piece is not None:
                    new_board.squares[file][rank] = Piece(piece.type, piece.color)
        return new_board


def get_file_char(file: int) -> str:
    """Convert file index to character."""
    return chr(ord('a') + file)


def get_rank_char(rank: int) -> str:
    """Convert rank index to character."""
    return str(rank + 1)
