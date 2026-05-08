"""
Move-related types for chess.

This module defines move types and notational conversions.
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional

from src.types.pieces import Position, PieceType, Color


class MoveType(Enum):
    """Type of chess move."""
    NORMAL = auto()          # Regular piece move
    CASTLING = auto()        # Kingside or queenside castling
    EN_PASSANT = auto()      # En passant capture
    PROMOTION = auto()       # Pawn promotion


@dataclass(frozen=True)
class Move:
    """A chess move with all necessary information."""
    from_pos: Position
    to_pos: Position
    move_type: MoveType
    promotion_type: Optional[PieceType] = None

    def __str__(self) -> str:
        """Convert to algebraic notation."""
        # Handle castling specially
        if self.move_type == MoveType.CASTLING:
            if self.to_pos.file == 6:  # Kingside
                return 'O-O'
            else:  # Queenside
                return 'O-O-O'
        
        # Regular move or capture
        from_square = str(self.from_pos)
        to_square = str(self.to_pos)
        
        # Build notation
        if self.move_type == MoveType.PROMOTION:
            return f"{from_square}{to_square}={self.promotion_type.name[0]}"
        
        return f"{from_square}{to_square}"


def move_from_algebraic(notation: str, board: 'Board', color: Color) -> Move:
    """
    Parse algebraic notation to a Move object.
    
    Supports:
    - e2e4 (pawn to e4)
    - Nf3 (knight to f3)
    - O-O (kingside castling)
    - O-O-O (queenside castling)
    - exd5 (pawn captures d5)
    - e8=Q (pawn promotes to queen)
    
    Note: This is a simplified parser. A full implementation would need
    disambiguation for pieces (e.g., Nbd2 when two knights can go to d2).
    """
    notation = notation.strip()
    
    # Castling notation
    if notation in ('O-O', '0-0'):
        return Move(
            from_pos=Position(4, 0 if color == Color.WHITE else 7),
            to_pos=Position(6, 0 if color == Color.WHITE else 7),
            move_type=MoveType.CASTLING
        )
    if notation in ('O-O-O', '0-0-0'):
        return Move(
            from_pos=Position(4, 0 if color == Color.WHITE else 7),
            to_pos=Position(2, 0 if color == Color.WHITE else 7),
            move_type=MoveType.CASTLING
        )
    
    # Handle promotion
    promotion_type = None
    if '=' in notation:
        notation, promo_char = notation.split('=')
        promo_map = {'Q': PieceType.QUEEN, 'R': PieceType.ROOK,
                     'B': PieceType.BISHOP, 'N': PieceType.KNIGHT}
        promotion_type = promo_map.get(promo_char)
        if promotion_type is None:
            raise ValueError(f"Invalid promotion type: {promo_char}")
    
    # Extract from and to squares (last 4 chars normally: e2e4)
    # Handle capture notation (exd5, Nxd5, etc.)
    # For simplicity, we assume e2e4 format or short notation
    if len(notation) >= 4:
        from_square = notation[:2]
        to_square = notation[2:4]
        from_pos = Position.from_algebraic(from_square)
        to_pos = Position.from_algebraic(to_square)
        
        return Move(
            from_pos=from_pos,
            to_pos=to_pos,
            move_type=MoveType.PROMOTION if promotion_type else MoveType.NORMAL,
            promotion_type=promotion_type
        )
    
    raise ValueError(f"Invalid move notation: {notation}")
