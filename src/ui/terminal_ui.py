"""
UI layer for chess.

Contains user interface components.
"""

from typing import Optional

from src.types.board import Board
from src.types.pieces import Color, PieceType


class TerminalUI:
    """Terminal-based UI for chess."""
    
    def __init__(self):
        self._board = None
    
    def display_board(self, board: Board) -> None:
        """Display the current board state."""
        # Inline board rendering to avoid utils import
        # Top border
        print("  +-----------------+")
        
        # Ranks 8 to 1
        for rank in range(7, -1, -1):
            # Rank number
            print(f"{rank + 1} |", end="")
            
            # Files a to h
            for file in range(8):
                piece = board.squares[file][rank]
                if piece is None:
                    print(" . ", end="")
                else:
                    symbol = self._get_piece_symbol(piece)
                    print(f" {symbol} ", end="")
            
            print("|")
        
        # Bottom border
        print("  +-----------------+")
        print("    a  b  c  d  e  f  g  h")
    
    def _get_piece_symbol(self, piece: 'Piece') -> str:
        """Get the Unicode symbol for a piece."""
        symbols = {
            (Color.WHITE, PieceType.PAWN): "♙",
            (Color.WHITE, PieceType.ROOK): "♖",
            (Color.WHITE, PieceType.KNIGHT): "♘",
            (Color.WHITE, PieceType.BISHOP): "♗",
            (Color.WHITE, PieceType.QUEEN): "♕",
            (Color.WHITE, PieceType.KING): "♔",
            (Color.BLACK, PieceType.PAWN): "♟",
            (Color.BLACK, PieceType.ROOK): "♜",
            (Color.BLACK, PieceType.KNIGHT): "♞",
            (Color.BLACK, PieceType.BISHOP): "♝",
            (Color.BLACK, PieceType.QUEEN): "♛",
            (Color.BLACK, PieceType.KING): "♚",
        }
        return symbols.get((piece.color, piece.type), "?")
    
    def display_message(self, message: str) -> None:
        """Display a message to the user."""
        print(message)
    
    def get_input(self, prompt: str = "> ") -> str:
        """Get user input."""
        return input(prompt)
    
    def get_move(self, board: Board, color: Color) -> 'Move':
        from src.types.moves import Move, MoveType
        from src.types.pieces import Position
        
        def parse_position(pos_str):
            if len(pos_str) != 2:
                raise ValueError(f"Invalid position: {pos_str}")
            file_char, rank_char = pos_str[0], pos_str[1]
            if file_char not in "abcdefgh":
                raise ValueError(f"Invalid file: {file_char}")
            if rank_char not in "12345678":
                raise ValueError(f"Invalid rank: {rank_char}")
            return Position(file=ord(file_char) - ord('a'), rank=int(rank_char) - 1)

        def parse_move_str(move_str, board, color):
            move_str = move_str.strip()
            if move_str == "O-O" or move_str == "0-0":
                if color == "WHITE":
                    return Move(from_pos=Position(file=4, rank=0), to_pos=Position(file=6, rank=0), move_type=MoveType.CASTLING)
                else:
                    return Move(from_pos=Position(file=4, rank=7), to_pos=Position(file=6, rank=7), move_type=MoveType.CASTLING)
            if move_str == "O-O-O" or move_str == "0-0-0":
                if color == "WHITE":
                    return Move(from_pos=Position(file=4, rank=0), to_pos=Position(file=2, rank=0), move_type=MoveType.CASTLING)
                else:
                    return Move(from_pos=Position(file=4, rank=7), to_pos=Position(file=2, rank=7), move_type=MoveType.CASTLING)
            if len(move_str) < 4:
                raise ValueError("Move too short")
            promotion = None
            if "=" in move_str:
                parts = move_str.split("=")
                move_str = parts[0]
                if len(parts) != 2 or len(parts[1]) != 1:
                    raise ValueError("Invalid promotion notation")
                promotion = parts[1].upper()
                if promotion not in "QRNB":
                    raise ValueError(f"Invalid promotion piece: {promotion}")
            if len(move_str) != 4:
                raise ValueError("Invalid move format")
            from_pos = parse_position(move_str[:2])
            to_pos = parse_position(move_str[2:4])
            move_type = MoveType.NORMAL
            piece = board.get(from_pos)
            if piece:
                if abs(to_pos.file - from_pos.file) == 2:
                    move_type = MoveType.CASTLING
                elif (piece.type == "PAWN" and ((color == "WHITE" and to_pos.rank == 7) or (color == "BLACK" and to_pos.rank == 0))):
                    move_type = MoveType.PAWN_PROMOTION
            return Move(from_pos=from_pos, to_pos=to_pos, move_type=move_type, promotion=piece.type if promotion else None)

        while True:
            try:
                move_str = self.get_input(f"{color.name.title()}'s move: ")
                return parse_move_str(move_str, board, color)
            except ValueError as e:
                self.display_message(f"Invalid move: {e}. Try again.")
    
    def set_board(self, board: Board) -> None:
        """Set the board reference for the UI."""
        self._board = board
