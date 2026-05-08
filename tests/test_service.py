"""
Unit tests for service layer.
"""

from src.service.game import GameEngine
from src.types.moves import Move, MoveType
from src.types.pieces import Color, Position


class TestGameEngine:
    def test_new_game_creates_initial_state(self):
        engine = GameEngine()
        state = engine.new_game()
        
        assert state is not None
        assert state.board is not None
        assert state.turn == Color.WHITE
        
        # Check initial pawn positions
        for file in range(8):
            assert state.board.get(Position(file=file, rank=1)) is not None
            assert state.board.get(Position(file=file, rank=6)) is not None
    
    def test_execute_move_valid_move(self):
        engine = GameEngine()
        engine.new_game()
        
        # Move white pawn from e2 to e4
        move = Move(from_pos=Position(file=4, rank=1), to_pos=Position(file=4, rank=3), move_type=MoveType.NORMAL)
        result = engine.execute_move(move)
        
        assert result is True
        assert engine.state.board.get(Position(file=4, rank=3)) is not None
        assert engine.state.board.get(Position(file=4, rank=1)) is None
    
    def test_execute_move_invalid_piece(self):
        engine = GameEngine()
        engine.new_game()
        
        # Try to move black piece during white's turn
        move = Move(from_pos=Position(file=4, rank=6), to_pos=Position(file=4, rank=4), move_type=MoveType.NORMAL)
        result = engine.execute_move(move)
        
        assert result is False
    
    def test_is_check_white_king(self):
        engine = GameEngine()
        engine.new_game()
        
        # Initial position - no check
        assert engine.is_check(Color.WHITE) is False
        assert engine.is_check(Color.BLACK) is False
    
    def test_is_checkmate(self):
        engine = GameEngine()
        engine.new_game()
        
        # Initial position - no checkmate
        assert engine.is_checkmate() is False
    
    def test_get_legal_moves_initial(self):
        engine = GameEngine()
        engine.new_game()
        
        moves = engine.get_legal_moves()
        
        # White has 20 possible moves: 8 pawn moves + 2 knight moves * 2 directions each
        assert len(moves) == 20
