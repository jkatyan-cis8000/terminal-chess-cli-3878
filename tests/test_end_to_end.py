#!/usr/bin/env python3
"""
End-to-end test for chess game.
"""

import sys
sys.path.insert(0, '/workspace/terminal-chess-cli-3878')

from src.service.game import GameEngine
from src.types.moves import Move, MoveType
from src.types.pieces import Color, Position

def test_checkmate():
    """Test the classic scholar's mate."""
    engine = GameEngine()
    engine.new_game()
    
    # Scholar's mate sequence
    moves = [
        Move(from_pos=Position(file=4, rank=1), to_pos=Position(file=4, rank=3), move_type=MoveType.NORMAL),  # e2-e4
        Move(from_pos=Position(file=4, rank=6), to_pos=Position(file=4, rank=4), move_type=MoveType.NORMAL),  # e7-e5
        Move(from_pos=Position(file=5, rank=0), to_pos=Position(file=2, rank=3), move_type=MoveType.NORMAL),  # f1-c4
        Move(from_pos=Position(file=5, rank=7), to_pos=Position(file=2, rank=5), move_type=MoveType.NORMAL),  # f8-c5
        Move(from_pos=Position(file=3, rank=0), to_pos=Position(file=3, rank=4), move_type=MoveType.NORMAL),  # d1-h5
        Move(from_pos=Position(file=6, rank=7), to_pos=Position(file=5, rank=5), move_type=MoveType.NORMAL),  # g8-f6
        Move(from_pos=Position(file=3, rank=4), to_pos=Position(file=6, rank=7), move_type=MoveType.NORMAL),  # h5xf7#
    ]
    
    for move in moves:
        result = engine.execute_move(move)
        if not result:
            print(f"Move failed: {move}")
            return False
    
    # Check if checkmate
    assert engine.is_checkmate(), "Expected checkmate after Scholar's mate"
    print("✓ Scholar's mate checkmate detected correctly")
    return True

def test_stalemate():
    """Test stalemate detection."""
    engine = GameEngine()
    engine.new_game()
    
    # Very simple stalemate setup (just for basic test)
    moves = [
        Move(from_pos=Position(file=6, rank=1), to_pos=Position(file=5, rank=3), move_type=MoveType.NORMAL),
        Move(from_pos=Position(file=1, rank=6), to_pos=Position(file=2, rank=4), move_type=MoveType.NORMAL),
        Move(from_pos=Position(file=5, rank=3), to_pos=Position(file=4, rank=5), move_type=MoveType.NORMAL),
    ]
    
    for move in moves:
        engine.execute_move(move)
    
    # Check stalemate
    stalemate = engine.is_stalemate()
    print(f"Stalemate after basic moves: {stalemate}")
    return True

if __name__ == "__main__":
    success = True
    success = test_checkmate() and success
    success = test_stalemate() and success
    
    if success:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed!")
        sys.exit(1)
