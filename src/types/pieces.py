"""
Pure type definitions for chess domain.

This module contains no business logic, only data structures that represent
chess concepts: pieces, positions, moves, and game state.
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional


class Color(Enum):
    """Piece color."""
    WHITE = auto()
    BLACK = auto()


class PieceType(Enum):
    """Piece type."""
    PAWN = auto()
    ROOK = auto()
    KNIGHT = auto()
    BISHOP = auto()
    QUEEN = auto()
    KING = auto()


@dataclass(frozen=True)
class Position:
    """A square on the chess board."""
    file: int  # 0 = a, 1 = b, ..., 7 = h
    rank: int  # 0 = 1, 1 = 2, ..., 7 = 8

    def __str__(self) -> str:
        """Convert to algebraic notation (e.g., 'e4')."""
        file_char = chr(ord('a') + self.file)
        rank_char = str(self.rank + 1)
        return f"{file_char}{rank_char}"

    @classmethod
    def from_algebraic(cls, notation: str) -> 'Position':
        """Parse algebraic notation (e.g., 'e4') to Position."""
        if len(notation) != 2:
            raise ValueError(f"Invalid position notation: {notation}")
        file_char, rank_char = notation[0], notation[1]
        file = ord(file_char) - ord('a')
        rank = int(rank_char) - 1
        if not (0 <= file <= 7 and 0 <= rank <= 7):
            raise ValueError(f"Position out of bounds: {notation}")
        return cls(file=file, rank=rank)


@dataclass(frozen=True)
class Piece:
    """A chess piece with type and color."""
    type: PieceType
    color: Color

    def __str__(self) -> str:
        """Unicode representation for display."""
        symbols = {
            PieceType.PAWN: '♟', PieceType.ROOK: '♜',
            PieceType.KNIGHT: '♞', PieceType.BISHOP: '♝',
            PieceType.QUEEN: '♛', PieceType.KING: '♚'
        }
        symbol = symbols[self.type]
        # White pieces use open symbols, black use filled
        if self.color == Color.WHITE:
            # Use white piece Unicode characters
            white_symbols = {
                PieceType.PAWN: '♙', PieceType.ROOK: '♖',
                PieceType.KNIGHT: '♘', PieceType.BISHOP: '♗',
                PieceType.QUEEN: '♕', PieceType.KING: '♔'
            }
            return white_symbols[self.type]
        return symbol





@dataclass(frozen=True)
class Move:
    """A chess move with all necessary information."""
    from_pos: Position
    to_pos: Position
    move_type: 'MoveType'
    promotion_type: Optional[PieceType] = None

    def __str__(self) -> str:
        """Convert to algebraic notation."""
        piece_symbol = '' if self.move_type == MoveType.NORMAL else ''
        capture = 'x' if self.from_pos != self.to_pos else ''
        
        # Build move notation
        from_square = str(self.from_pos)
        to_square = str(self.to_pos)
        
        if self.move_type == MoveType.CASTLING:
            if self.to_pos.file == 6:  # Kingside
                return 'O-O'
            else:  # Queenside
                return 'O-O-O'
        
        if self.move_type == MoveType.PROMOTION:
            return f"{from_square}{to_square}={self.promotion_type.name[0]}"
        
        return f"{from_square}{to_square}"


@dataclass
class CastlingRights:
    """Castling rights for both players."""
    white_kingside: bool = True
    white_queenside: bool = True
    black_kingside: bool = True
    black_queenside: bool = True

    def copy(self) -> 'CastlingRights':
        """Create a copy of castling rights."""
        return CastlingRights(
            white_kingside=self.white_kingside,
            white_queenside=self.white_queenside,
            black_kingside=self.black_kingside,
            black_queenside=self.black_queenside,
        )
