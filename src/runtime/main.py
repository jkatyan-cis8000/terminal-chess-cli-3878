"""
Runtime layer for chess.

Contains the main entry point and game loop coordinator.
Runtime coordinates between service (game logic) and higher layers.
"""

import sys

from src.types.pieces import Color, Position, PieceType
from src.types.moves import MoveType, Move
from src.service import GameEngine


def run_game() -> None:
    """Main game loop coordinator for terminal chess."""
    engine = GameEngine()
    
    def display_board(board):
        """Display the current board state."""
        print("  +-----------------+")
        for rank in range(7, -1, -1):
            print(f"{rank + 1} |", end="")
            for file in range(8):
                piece = board.squares[file][rank]
                if piece is None:
                    print(" . ", end="")
                else:
                    symbol = get_piece_symbol(piece)
                    print(f" {symbol} ", end="")
            print("|")
        print("  +-----------------+")
        print("    a  b  c  d  e  f  g  h")
    
    def get_piece_symbol(piece):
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
    
    def display_message(message):
        """Display a message to the user."""
        print(message)
    
    def get_input(prompt="> "):
        """Get user input."""
        return input(prompt)
    
    def parse_move(move_str, board, color):
        """Parse move from algebraic notation."""
        move_str = move_str.strip()
        
        if move_str in ("O-O", "0-0"):
            # Kingside castling
            if color == Color.WHITE:
                return Move(
                    from_pos=Position(file=4, rank=0),
                    to_pos=Position(file=6, rank=0),
                    move_type=MoveType.KING_SIDE_CASTLE
                )
            else:
                return Move(
                    from_pos=Position(file=4, rank=7),
                    to_pos=Position(file=6, rank=7),
                    move_type=MoveType.KING_SIDE_CASTLE
                )
        
        if move_str in ("O-O-O", "0-0-0"):
            # Queenside castling
            if color == Color.WHITE:
                return Move(
                    from_pos=Position(file=4, rank=0),
                    to_pos=Position(file=2, rank=0),
                    move_type=MoveType.QUEEN_SIDE_CASTLE
                )
            else:
                return Move(
                    from_pos=Position(file=4, rank=7),
                    to_pos=Position(file=2, rank=7),
                    move_type=MoveType.QUEEN_SIDE_CASTLE
                )
        
        # Standard notation: e2e4 or e2e4Q (promotion)
        if len(move_str) >= 4:
            try:
                from_file = ord(move_str[0]) - ord('a')
                from_rank = int(move_str[1]) - 1
                to_file = ord(move_str[2]) - ord('a')
                to_rank = int(move_str[3]) - 1
                
                move_type = MoveType.NORMAL
                if len(move_str) == 5 and move_str[4].upper() == 'Q':
                    move_type = MoveType.PROMOTION
                
                return Move(
                    from_pos=Position(file=from_file, rank=from_rank),
                    to_pos=Position(file=to_file, rank=to_rank),
                    move_type=move_type
                )
            except (ValueError, IndexError):
                pass
        
        raise ValueError(f"Invalid move notation: {move_str}")
    
    # Initialize new game
    state = engine.new_game()
    
    # Main game loop
    while True:
        # Check for end conditions
        if engine.is_checkmate():
            winner = "Black" if state.turn == Color.WHITE else "White"
            display_message(f"Checkmate! {winner} wins!")
            break
        
        if engine.is_stalemate():
            display_message("Stalemate! The game is a draw.")
            break
        
        if engine.is_check(state.turn):
            display_message(f"{state.turn.name.title()} is in check!")
        
        # Display board
        display_board(state.board)
        
        # Get move from current player
        display_message(f"{state.turn.name.title()}'s turn to move.")
        
        while True:
            try:
                move_str = get_input(f"{state.turn.name.title()}'s move: ")
                move = parse_move(move_str, state.board, state.turn)
                
                # Execute the move
                if engine.execute_move(move):
                    break
                else:
                    display_message("Invalid move. Try again.")
            except ValueError as e:
                display_message(f"Invalid input: {e}. Try again.")
            except KeyboardInterrupt:
                display_message("\nGame interrupted. Exiting...")
                sys.exit(0)
            except EOFError:
                display_message("\nInput ended. Exiting...")
                sys.exit(0)


if __name__ == "__main__":
    run_game()
