"""
Utils layer for chess.

Contains utility functions for notation parsing and terminal display.
"""

from src.types.pieces import Position, Piece, Color
from src.types.board import Board
from src.types.moves import Move, MoveType
from src.config.constants import RANKS, FILES


def parse_move(notation: str, board: Board, color: Color) -> Move:
    """
    Parse a move notation string into a Move object.
    
    Supports:
    - e2e4 (pawn to e4)
    - Nf3 (knight to f3)
    - O-O (kingside castling)
    - O-O-O (queenside castling)
    - exd5 (pawn captures d5)
    - e8=Q (pawn promotes to queen)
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
    
    # Extract from and to squares (e2e4 format)
    if len(notation) >= 4:
        from_square = notation[:2]
        to_square = notation[2:4]
        
        if len(from_square) == 2 and len(to_square) == 2:
            from_pos = Position.from_algebraic(from_square)
            to_pos = Position.from_algebraic(to_square)
            
            return Move(
                from_pos=from_pos,
                to_pos=to_pos,
                move_type=MoveType.PROMOTION if promotion_type else MoveType.NORMAL,
                promotion_type=promotion_type
            )
    
    raise ValueError(f"Invalid move notation: {notation}")


def format_move(move: Move) -> str:
    """
    Format a Move object as a human-readable string.
    
    Returns:
        A string like "e2 to e4" or "O-O" for castling.
    """
    if move.move_type == MoveType.CASTLING:
        if move.to_pos.file == 6:
            return "O-O (kingside)"
        else:
            return "O-O-O (queenside)"
    
    from_square = str(move.from_pos)
    to_square = str(move.to_pos)
    
    if move.move_type == MoveType.PROMOTION:
        return f"{from_square} to {to_square} = {move.promotion_type.name}"
    
    return f"{from_square} to {to_square}"


def display_board(board: Board) -> None:
    """
    Display the board in the terminal.
    
    Uses Unicode chess pieces and ranks/files labels.
    """
    # Print header with file labels
    print("  a b c d e f g h")
    print("  ---------------")
    
    # Print each rank (8 down to 1)
    for rank in range(7, -1, -1):
        rank_str = f"{rank + 1}|"
        for file in range(8):
            piece = board.get(Position(file, rank))
            if piece:
                rank_str += f" {piece}"
            else:
                rank_str += " ."
        rank_str += f" |{rank + 1}"
        print(rank_str)
    
    print("  ---------------")
    print("  a b c d e f g h")
