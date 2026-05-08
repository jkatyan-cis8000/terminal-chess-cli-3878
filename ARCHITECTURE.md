# ARCHITECTURE.md

Written by team-lead before spawning teammates. This is the shared blueprint —
teammates read it to understand what they are building and how their module fits.
Update it when the structure changes; do not let it drift from the actual code.

## Module Structure

### Types Layer (src/types/)
- `pieces.py`: Piece, Color, PieceType enums and dataclasses
- `board.py`: Position (file, rank), Square, Board representation
- `moves.py`: Move, MoveType, CastlingSide enums, notation parsing types

### Config Layer (src/config/)
- `constants.py`: Board dimensions (8x8), initial setup configuration

### Repo Layer (src/repo/)
- `storage.py`: Optional - game state persistence (save/load games)

### Providers Layer (src/providers/)
- `validation.py`: MoveValidator class - legal move generation, check detection
- `check_detector.py`: CheckDetector class - is_in_check, is_checkmate, is_stalemate

### Service Layer (src/service/)
- `game_state.py`: GameState class - board, turn, castling rights, en passant
- `game_logic.py`: GameEngine class - apply_move, undo_last_move, game loop

### Utils Layer (src/utils/)
- `notation_parser.py`: parse_standard_notation(), format_move_for_display()
- `terminal_display.py`: render_board(), clear_screen(), prompt_for_input()

### UI Layer (src/ui/)
- `terminal.py`: TerminalUI class - display game state, parse user input
- `cli.py`: Command line interface integration

### Runtime Layer (src/runtime/)
- `main.py`: Entry point, wire all components together, run game loop

## Interfaces

### Types Exposed

**pieces.py**:
- `Color` enum: WHITE, BLACK
- `PieceType` enum: PAWN, ROOK, KNIGHT, BISHOP, QUEEN, KING
- `Piece(dataclass)`: type: PieceType, color: Color
- `Position(dataclass)`: file: int (0-7), rank: int (0-7)
- `Square(dataclass)`: position: Position, piece: Piece | None
- `MoveType` enum: NORMAL, CASTLING, EN_PASSANT, PROMOTION
- `Move(dataclass)`: from_pos: Position, to_pos: Position, move_type: MoveType, promotion_type: PieceType | None

### Provider Exposed

**validation.py**:
- `MoveValidator` class:
  - `get_legal_moves(board: Board, color: Color) -> list[Move]` - all legal moves for a color
  - `is_legal_move(board: Board, move: Move, color: Color) -> bool` - validate single move
  - `is_check(board: Board, color: Color) -> bool` - is king in check?

**check_detector.py**:
- `CheckDetector` class:
  - `is_checkmate(board: Board, color: Color) -> bool` - checkmate detection
  - `is_stalemate(board: Board, color: Color) -> bool` - stalemate detection
  - `get_check_status(board: Board, color: Color) -> CheckStatus` enum

### Service Exposed

**game_state.py**:
- `GameState` class:
  - `board: list[list[Piece | None]]` - 8x8 board
  - `turn: Color` - whose turn
  - `castling_rights: CastlingRights` - which castling moves still available
  - `en_passant_target: Position | None` - square where en passant capture is valid
  - `halfmove_clock: int` - for 50-move rule
  - `fullmove_number: int` - increment on each black move

**game_logic.py**:
- `GameEngine` class:
  - `apply_move(state: GameState, move: Move) -> None` - execute move, update state
  - `undo_move(state: GameState, previous_state: GameState) -> None` - revert state
  - `get_game_status(state: GameState) -> GameStatus` enum

### UI Exposed

**terminal.py**:
- `TerminalUI` class:
  - `display(board: Board, current_turn: Color, game_status: GameStatus) -> None` - print board
  - `get_input(prompt: str) -> str` - read user input
  - `format_move_input() -> str` - prompt for move in algebraic notation

## Shared Data Structures

```python
# Move notation examples:
# e2e4      - pawn to e4
# Nf3       - knight to f3
# O-O       - kingside castling
# O-O-O     - queenside castling
# exd5      - pawn captures d5
# e8=Q      - pawn promotes to queen
# O-O-O+    - castling with check
# e8=Q#     - promotion and checkmate

# CastlingRights:
# white_kingside: bool
# white_queenside: bool
# black_kingside: bool
# black_queenside: bool
```

## External Dependencies

No external dependencies required. Pure Python implementation using standard library.

## Layer Dependency Graph

```
types (base) ← config ← repo ← service ← runtime ← ui
                      ↑              ↑
                      └─ providers ←┘
                      ↑
                      └─ utils (leaf)
```

All imports must follow this forward dependency chain. No circular dependencies allowed.
