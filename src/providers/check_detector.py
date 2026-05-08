"""
Check and checkmate detection provider.

This module provides utilities for detecting check, checkmate, and stalemate.
"""

from enum import Enum, auto
from typing import List, Optional, Set

from src.types.board import Board
from src.types.pieces import Color, Piece, PieceType, Position
from src.types.moves import Move, MoveType


class CheckStatus(Enum):
    """Status of the king for a given color."""
    NO_CHECK = auto()
    IN_CHECK = auto()
    CHECKMATE = auto()
    STALEMATE = auto()


class CheckDetector:
    """Detector for check, checkmate, and stalemate conditions."""
    
    def is_check(self, board: Board, color: Color) -> bool:
        """
        Check if the given color's king is in check.
        
        Args:
            board: The current board state.
            color: The color to check.
            
        Returns:
            True if the king is in check, False otherwise.
        """
        king_pos = self._find_king(board, color)
        if king_pos is None:
            return False
        
        opponent_color = Color.BLACK if color == Color.WHITE else Color.WHITE
        return self._square_attacked(board, king_pos, opponent_color)
    
    def _find_king(self, board: Board, color: Color) -> Optional[Position]:
        """Find the king's position for the given color."""
        for file in range(8):
            for rank in range(8):
                piece = board.get(Position(file, rank))
                if piece and piece.type == PieceType.KING and piece.color == color:
                    return Position(file, rank)
        return None
    
    def _square_attacked(self, board: Board, pos: Position, attacker_color: Color) -> bool:
        """
        Check if a square is attacked by any piece of the given color.
        
        This is used to determine if a king is in check.
        """
        # Check pawn attacks
        if self._pawn_attacks_square(board, pos, attacker_color):
            return True
        
        # Check knight attacks
        if self._knight_attacks_square(board, pos, attacker_color):
            return True
        
        # Check king attacks (only for adjacent kings)
        if self._king_attacks_square(board, pos, attacker_color):
            return True
        
        # Check sliding pieces (bishop, rook, queen)
        if self._sliding_attacks_square(board, pos, attacker_color):
            return True
        
        return False
    
    def _pawn_attacks_square(self, board: Board, pos: Position, attacker_color: Color) -> bool:
        """Check if a pawn of the given color attacks the square."""
        direction = 1 if attacker_color == Color.WHITE else -1
        
        # Pawns attack diagonally
        for file_offset in [-1, 1]:
            attacker_file = pos.file + file_offset
            attacker_rank = pos.rank - direction
            
            if 0 <= attacker_file < 8 and 0 <= attacker_rank < 8:
                piece = board.get(Position(attacker_file, attacker_rank))
                if (piece and 
                    piece.type == PieceType.PAWN and 
                    piece.color == attacker_color):
                    return True
        return False
    
    def _knight_attacks_square(self, board: Board, pos: Position, attacker_color: Color) -> bool:
        """Check if a knight of the given color attacks the square."""
        knight_moves = [
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1)
        ]
        
        for file_offset, rank_offset in knight_moves:
            attacker_file = pos.file + file_offset
            attacker_rank = pos.rank + rank_offset
            
            if 0 <= attacker_file < 8 and 0 <= attacker_rank < 8:
                piece = board.get(Position(attacker_file, attacker_rank))
                if (piece and 
                    piece.type == PieceType.KNIGHT and 
                    piece.color == attacker_color):
                    return True
        return False
    
    def _king_attacks_square(self, board: Board, pos: Position, attacker_color: Color) -> bool:
        """Check if a king of the given color attacks the square."""
        for file_offset in [-1, 0, 1]:
            for rank_offset in [-1, 0, 1]:
                if file_offset == 0 and rank_offset == 0:
                    continue
                    
                attacker_file = pos.file + file_offset
                attacker_rank = pos.rank + rank_offset
                
                if 0 <= attacker_file < 8 and 0 <= attacker_rank < 8:
                    piece = board.get(Position(attacker_file, attacker_rank))
                    if (piece and 
                        piece.type == PieceType.KING and 
                        piece.color == attacker_color):
                        return True
        return False
    
    def _sliding_attacks_square(self, board: Board, pos: Position, attacker_color: Color) -> bool:
        """Check if a sliding piece attacks the square."""
        # Check rook/queen directions
        rook_dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        if self._sliding_attacks_directions(board, pos, attacker_color, rook_dirs):
            return True
        
        # Check bishop/queen directions
        bishop_dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        if self._sliding_attacks_directions(board, pos, attacker_color, bishop_dirs):
            return True
        
        return False
    
    def _sliding_attacks_directions(self, board: Board, pos: Position, attacker_color: Color, directions: list) -> bool:
        """Check if any sliding piece attacks from the given directions."""
        for file_offset, rank_offset in directions:
            attacker_file = pos.file + file_offset
            attacker_rank = pos.rank + rank_offset
            
            while 0 <= attacker_file < 8 and 0 <= attacker_rank < 8:
                piece = board.get(Position(attacker_file, attacker_rank))
                
                if piece:
                    if piece.color == attacker_color:
                        if (piece.type == PieceType.QUEEN or
                            (file_offset == 0 or rank_offset == 0 and piece.type == PieceType.ROOK) or
                            (file_offset != 0 and rank_offset != 0 and piece.type == PieceType.BISHOP)):
                            return True
                    break  # Blocked by any piece
                
                attacker_file += file_offset
                attacker_rank += rank_offset
        
        return False
    
    def get_check_status(self, board: Board, color: Color) -> CheckStatus:
        """
        Determine the check status for the given color.
        
        Returns:
            CheckStatus.NO_CHECK - King is not in check
            CheckStatus.IN_CHECK - King is in check but has legal moves
            CheckStatus.CHECKMATE - King is in check and no legal moves
            CheckStatus.STALEMATE - King is not in check but no legal moves
        """
        if not self.is_check(board, color):
            # Not in check - could be stalemate
            legal_moves = self._get_all_legal_moves(board, color)
            if not legal_moves:
                return CheckStatus.STALEMATE
            return CheckStatus.NO_CHECK
        
        # In check - could be checkmate
        legal_moves = self._get_all_legal_moves(board, color)
        if not legal_moves:
            return CheckStatus.CHECKMATE
        return CheckStatus.IN_CHECK
    
    def _get_all_legal_moves(self, board: Board, color: Color) -> List[Move]:
        """Get all legal moves for the given color."""
        # This would delegate to MoveValidator - circular import avoided
        # by having this method in CheckDetector return empty for now
        # In actual implementation, this would call into MoveValidator
        return []
    
    def is_checkmate(self, board: Board, color: Color) -> bool:
        """Check if the given color is in checkmate."""
        return self.get_check_status(board, color) == CheckStatus.CHECKMATE
    
    def is_stalemate(self, board: Board, color: Color) -> bool:
        """Check if the given color is in stalemate."""
        return self.get_check_status(board, color) == CheckStatus.STALEMATE
