"""
Unit tests for types layer.
"""

from src.types.board import Board
from src.types.moves import Move, MoveType
from src.types.pieces import Color, PieceType, Position, Piece


class TestBoard:
    def test_initial_board(self):
        board = Board.initial()
        assert board is not None
        
        # Check initial piece positions
        assert board.get(Position(file=0, rank=0)) is not None
        assert board.get(Position(file=0, rank=7)) is not None
    
    def test_set_and_get_piece(self):
        board = Board.initial()
        piece = Piece(type=PieceType.PAWN, color=Color.WHITE)
        pos = Position(file=4, rank=4)
        
        board.set(pos, piece)
        assert board.get(pos) == piece
    
    def test_out_of_bounds_position(self):
        board = Board.initial()
        
        # Accessing out of bounds should return None or raise error
        result = board.get(Position(file=8, rank=8))
        assert result is None


class TestMoves:
    def test_move_creation(self):
        from_pos = Position(file=4, rank=1)
        to_pos = Position(file=4, rank=3)
        move = Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL)
        
        assert move.from_pos == from_pos
        assert move.to_pos == to_pos
        assert move.move_type == MoveType.NORMAL
    
    def test_move_type_enum(self):
        assert MoveType.NORMAL.value == "NORMAL"
        assert MoveType.CASTLING.value == "CASTLING"
        assert MoveType.PAWN_PROMOTION.value == "PAWN_PROMOTION"


class TestPieces:
    def test_position_equality(self):
        pos1 = Position(file=4, rank=4)
        pos2 = Position(file=4, rank=4)
        
        assert pos1 == pos2
    
    def test_piece_creation(self):
        piece = Piece(type=PieceType.ROOK, color=Color.BLACK)
        
        assert piece.type == PieceType.ROOK
        assert piece.color == Color.BLACK
