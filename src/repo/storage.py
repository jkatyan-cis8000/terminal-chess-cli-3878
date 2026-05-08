"""
Repo layer for chess.

Contains optional persistence and storage operations for game state.
"""

from typing import List, Optional
from dataclasses import dataclass

from src.types.pieces import Color, Move, CastlingRights
from src.types.board import Board, Position


@dataclass
class GameState:
    """Complete game state including board, turn, and history."""
    board: Board
    turn: Color
    castling_rights: CastlingRights
    en_passant_target: Optional[Position] = None
    halfmove_clock: int = 0  # For 50-move rule
    fullmove_number: int = 1  # Increment on each black move
    move_history: List[Move] = None

    def __post_init__(self):
        if self.move_history is None:
            self.move_history = []


class GameStorage:
    """Optional persistence interface for game state."""
    
    def save_game(self, state: GameState, filename: str) -> None:
        """Save game state to file."""
        # Implementation for saving to JSON or similar
        pass
    
    def load_game(self, filename: str) -> Optional[GameState]:
        """Load game state from file, or None if not found."""
        # Implementation for loading from JSON or similar
        return None
    
    def list_saved_games(self) -> List[str]:
        """List available saved game filenames."""
        return []
