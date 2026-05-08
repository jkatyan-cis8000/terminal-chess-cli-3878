"""
Utils layer for chess.

Contains utility functions and helpers.
"""

from src.types.board import Board
from src.types.moves import Move, MoveType
from src.types.pieces import Color, Position


def parse_move(move_str: str, board: Board, color: Color) -> Move:
    """
    Parse a move string into a Move object.
    
    Supports:
    - Standard notation: e2e4 (from e2 to e4)
    - Castling: O-O (kingside), O-O-O (queenside)
    - Promotion: e7e8=Q, e7e8=Q+
    
    Raises ValueError if the move is invalid.
    """
    move_str = move_str.strip()
    
    # Castling notation
    if move_str == "O-O" or move_str == "0-0":
        return _parse_castling_kingside(board, color)
    if move_str == "O-O-O" or move_str == "0-0-0":
        return _parse_castling_queenside(board, color)
    
    # Standard notation with optional promotion
    if len(move_str) < 4:
        raise ValueError("Move too short")
    
    # Check for promotion
    promotion = None
    if "=" in move_str:
        parts = move_str.split("=")
        move_str = parts[0]
        if len(parts) != 2 or len(parts[1]) != 1:
            raise ValueError("Invalid promotion notation")
        promotion = parts[1].upper()
        if promotion not in "QRNB":
            raise ValueError(f"Invalid promotion piece: {promotion}")
    
    # Parse from and to positions
    if len(move_str) != 4:
        raise ValueError("Invalid move format")
    
    from_pos = _parse_position(move_str[:2])
    to_pos = _parse_position(move_str[2:4])
    
    # Determine move type
    move_type = MoveType.NORMAL
    piece = board.get(from_pos)
    if piece:
        if abs(to_pos.file - from_pos.file) == 2:
            move_type = MoveType.CASTLING
        elif (piece.type == "PAWN" and 
              ((color == "WHITE" and to_pos.rank == 7) or 
               (color == "BLACK" and to_pos.rank == 0))):
            move_type = MoveType.PAWN_PROMOTION
    
    return Move(
        from_pos=from_pos,
        to_pos=to_pos,
        move_type=move_type,
        promotion=piece.type if promotion else None
    )


def _parse_position(pos_str: str) -> Position:
    """Parse a position string like 'e2' into a Position object."""
    if len(pos_str) != 2:
        raise ValueError(f"Invalid position: {pos_str}")
    
    file_char = pos_str[0]
    rank_char = pos_str[1]
    
    if file_char not in "abcdefgh":
        raise ValueError(f"Invalid file: {file_char}")
    if rank_char not in "12345678":
        raise ValueError(f"Invalid rank: {rank_char}")
    
    file = ord(file_char) - ord('a')
    rank = int(rank_char) - 1
    
    return Position(file=file, rank=rank)


def _parse_castling_kingside(board: Board, color: Color) -> Move:
    """Parse kingside castling (O-O)."""
    if color == "WHITE":
        return Move(
            from_pos=Position(file=4, rank=0),
            to_pos=Position(file=6, rank=0),
            move_type=MoveType.CASTLING
        )
    else:
        return Move(
            from_pos=Position(file=4, rank=7),
            to_pos=Position(file=6, rank=7),
            move_type=MoveType.CASTLING
        )


def _parse_castling_queenside(board: Board, color: Color) -> Move:
    """Parse queenside castling (O-O-O)."""
    if color == "WHITE":
        return Move(
            from_pos=Position(file=4, rank=0),
            to_pos=Position(file=2, rank=0),
            move_type=MoveType.CASTLING
        )
    else:
        return Move(
            from_pos=Position(file=4, rank=7),
            to_pos=Position(file=2, rank=7),
            move_type=MoveType.CASTLING
        )
