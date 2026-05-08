"""
Move validation provider.

This module provides move validation and legal move generation.
"""

from typing import List, Optional, Set, Tuple

from src.types.board import Board
from src.types.pieces import Color, Piece, PieceType, Position, CastlingRights
from src.types.moves import Move, MoveType
from src.config import constants


class MoveValidator:
    """Validator for chess moves and generator of legal moves."""
    
    def is_legal_move(self, board: Board, move: Move, color: Color) -> bool:
        """
        Check if a move is legal for the given color.
        
        Args:
            board: The current board state.
            move: The move to validate.
            color: The color making the move.
            
        Returns:
            True if the move is legal, False otherwise.
        """
        # Check if piece exists at from_pos
        piece = board.get(move.from_pos)
        if piece is None or piece.color != color:
            return False
        
        # Generate all pseudo-legal moves from this position
        pseudo_moves = self._get_pseudo_legal_moves(board, move.from_pos, color)
        
        # Check if this move is in the pseudo-legal moves
        move_in_pseudo = False
        for pseudo_move in pseudo_moves:
            if (pseudo_move.from_pos == move.from_pos and 
                pseudo_move.to_pos == move.to_pos and
                pseudo_move.move_type == move.move_type):
                move_in_pseudo = True
                break
        
        if not move_in_pseudo:
            return False
        
        # Make the move and check if king ends up in check
        test_board = board.copy()
        self._apply_move_to_board(test_board, move)
        
        # If the king is in check after the move, it's illegal
        from src.providers.check_detector import CheckDetector
        detector = CheckDetector()
        if detector.is_check(test_board, color):
            return False
        
        return True
    
    def _apply_move_to_board(self, board: Board, move: Move) -> None:
        """Apply a move to a board (internal helper)."""
        piece = board.get(move.from_pos)
        if piece is None:
            return
        
        # Move the piece
        board.set(move.from_pos, None)
        
        if move.move_type == MoveType.EN_PASSANT:
            # Remove the captured pawn
            capture_pos = Position(move.to_pos.file, move.from_pos.rank)
            board.set(capture_pos, None)
        
        board.set(move.to_pos, piece)
    
    def _get_pseudo_legal_moves(self, board: Board, from_pos: Position, color: Color) -> List[Move]:
        """Get all pseudo-legal moves (ignoring check) from a position."""
        piece = board.get(from_pos)
        if piece is None or piece.color != color:
            return []
        
        moves = []
        
        if piece.type == PieceType.PAWN:
            moves.extend(self._get_pawn_moves(board, from_pos, color))
        elif piece.type == PieceType.ROOK:
            moves.extend(self._get_rook_moves(board, from_pos, color))
        elif piece.type == PieceType.KNIGHT:
            moves.extend(self._get_knight_moves(board, from_pos, color))
        elif piece.type == PieceType.BISHOP:
            moves.extend(self._get_bishop_moves(board, from_pos, color))
        elif piece.type == PieceType.QUEEN:
            moves.extend(self._get_queen_moves(board, from_pos, color))
        elif piece.type == PieceType.KING:
            moves.extend(self._get_king_moves(board, from_pos, color))
        
        return moves
    
    def _get_pawn_moves(self, board: Board, from_pos: Position, color: Color) -> List[Move]:
        """Get all pawn moves from a position."""
        moves = []
        direction = 1 if color == Color.WHITE else -1
        start_rank = constants.INITIAL_PAWN_RANK_WHITE if color == Color.WHITE else constants.INITIAL_PAWN_RANK_BLACK
        promotion_rank = constants.PROMOTION_RANK_WHITE if color == Color.WHITE else constants.PROMOTION_RANK_BLACK
        
        # Forward move
        forward_rank = from_pos.rank + direction
        if 0 <= forward_rank < 8:
            if board.get(Position(from_pos.file, forward_rank)) is None:
                # Single push
                to_pos = Position(from_pos.file, forward_rank)
                if forward_rank == promotion_rank:
                    for promo_type in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                        moves.append(Move(from_pos, to_pos, MoveType.PROMOTION, promo_type))
                else:
                    moves.append(Move(from_pos, to_pos, MoveType.NORMAL))
                
                # Double push from start
                if from_pos.rank == start_rank:
                    double_rank = from_pos.rank + 2 * direction
                    if 0 <= double_rank < 8:
                        if board.get(Position(from_pos.file, double_rank)) is None:
                            moves.append(Move(from_pos, Position(from_pos.file, double_rank), MoveType.NORMAL))
        
        # Captures
        for file_offset in [-1, 1]:
            capture_file = from_pos.file + file_offset
            if 0 <= capture_file < 8:
                capture_pos = Position(capture_file, from_pos.rank + direction)
                piece = board.get(capture_pos)
                if piece and piece.color != color:
                    to_pos = capture_pos
                    if from_pos.rank + direction == promotion_rank:
                        for promo_type in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                            moves.append(Move(from_pos, to_pos, MoveType.PROMOTION, promo_type))
                    else:
                        moves.append(Move(from_pos, to_pos, MoveType.NORMAL))
                
                # En passant
                # (Would check en_passant_target here in a complete implementation)
        
        return moves
    
    def _get_rook_moves(self, board: Board, from_pos: Position, color: Color) -> List[Move]:
        """Get all rook moves from a position."""
        return self._get_sliding_moves(board, from_pos, color, [(0, 1), (0, -1), (1, 0), (-1, 0)])
    
    def _get_bishop_moves(self, board: Board, from_pos: Position, color: Color) -> List[Move]:
        """Get all bishop moves from a position."""
        return self._get_sliding_moves(board, from_pos, color, [(1, 1), (1, -1), (-1, 1), (-1, -1)])
    
    def _get_queen_moves(self, board: Board, from_pos: Position, color: Color) -> List[Move]:
        """Get all queen moves from a position."""
        return self._get_sliding_moves(board, from_pos, color, [
            (0, 1), (0, -1), (1, 0), (-1, 0),
            (1, 1), (1, -1), (-1, 1), (-1, -1)
        ])
    
    def _get_knight_moves(self, board: Board, from_pos: Position, color: Color) -> List[Move]:
        """Get all knight moves from a position."""
        moves = []
        knight_offsets = [
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1)
        ]
        
        for file_offset, rank_offset in knight_offsets:
            to_file = from_pos.file + file_offset
            to_rank = from_pos.rank + rank_offset
            if 0 <= to_file < 8 and 0 <= to_rank < 8:
                to_pos = Position(to_file, to_rank)
                piece = board.get(to_pos)
                if piece is None or piece.color != color:
                    moves.append(Move(from_pos, to_pos, MoveType.NORMAL))
        
        return moves
    
    def _get_king_moves(self, board: Board, from_pos: Position, color: Color) -> List[Move]:
        """Get all king moves from a position."""
        moves = []
        
        # Normal king moves
        for file_offset in [-1, 0, 1]:
            for rank_offset in [-1, 0, 1]:
                if file_offset == 0 and rank_offset == 0:
                    continue
                to_file = from_pos.file + file_offset
                to_rank = from_pos.rank + rank_offset
                if 0 <= to_file < 8 and 0 <= to_rank < 8:
                    to_pos = Position(to_file, to_rank)
                    piece = board.get(to_pos)
                    if piece is None or piece.color != color:
                        moves.append(Move(from_pos, to_pos, MoveType.NORMAL))
        
        # Castling (would check castling rights here in a complete implementation)
        
        return moves
    
    def _get_sliding_moves(self, board: Board, from_pos: Position, color: Color, directions: list) -> List[Move]:
        """Get sliding piece moves in given directions."""
        moves = []
        
        for file_offset, rank_offset in directions:
            to_file = from_pos.file + file_offset
            to_rank = from_pos.rank + rank_offset
            
            while 0 <= to_file < 8 and 0 <= to_rank < 8:
                to_pos = Position(to_file, to_rank)
                piece = board.get(to_pos)
                
                if piece is None:
                    moves.append(Move(from_pos, to_pos, MoveType.NORMAL))
                elif piece.color != color:
                    moves.append(Move(from_pos, to_pos, MoveType.NORMAL))
                    break
                else:
                    break
                
                to_file += file_offset
                to_rank += rank_offset
        
        return moves
    
    def get_legal_moves(self, board: Board, color: Color) -> List[Move]:
        """
        Get all legal moves for a given color.
        
        Args:
            board: The current board state.
            color: The color to get moves for.
            
        Returns:
            List of all legal moves.
        """
        legal_moves = []
        
        for file in range(8):
            for rank in range(8):
                from_pos = Position(file, rank)
                piece = board.get(from_pos)
                
                if piece and piece.color == color:
                    pseudo_moves = self._get_pseudo_legal_moves(board, from_pos, color)
                    for move in pseudo_moves:
                        if self.is_legal_move(board, move, color):
                            legal_moves.append(move)
        
        return legal_moves
