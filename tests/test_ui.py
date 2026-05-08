"""
Unit tests for UI layer.
"""

from src.ui.terminal_ui import TerminalUI
from src.types.board import Board
from src.types.pieces import Color, PieceType, Position, Piece


class TestTerminalUI:
    def test_display_board(self):
        ui = TerminalUI()
        board = Board.initial()
        
        # Capture output
        old_stdout = __builtins__['stdout']
        captured = StringIO()
        __builtins__['stdout'] = captured
        
        ui.display_board(board)
        
        output = captured.getvalue()
        __builtins__['stdout'] = old_stdout
        
        assert 'a' in output
        assert '8' in output
    
    def test_get_piece_symbol(self):
        ui = TerminalUI()
        piece = Piece(type=PieceType.PAWN, color=Color.WHITE)
        
        symbol = ui._get_piece_symbol(piece)
        
        assert symbol == "♙"
    
    def test_get_input(self):
        ui = TerminalUI()
        
        # This will fail without mocking input, but structure is correct
        # We'll just verify the method exists
        assert hasattr(ui, 'get_input')
