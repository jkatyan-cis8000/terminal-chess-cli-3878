"""
Service layer for chess - game engine module.

Contains the main GameEngine class for game state management.
"""
from src.types.board import Board, Position
from src.types.moves import Move, MoveType
from src.types.pieces import Color, PieceType


class GameEngine:
    
    def __init__(self):
        self.state = None
    
    def new_game(self) -> 'GameState':
        """Start a new game and return its initial state."""
        from src.repo.storage import GameState, CastlingRights
        board = Board.initial()
        state = GameState(
            board=board,
            turn=Color.WHITE,
            castling_rights=CastlingRights()
        )
        self.state = state
        return state
    
    def execute_move(self, move: Move) -> bool:
        """
        Execute a move and update game state.
        Returns True if move was valid, False otherwise.
        """
        if not self.state:
            return False
        piece = self.state.board.get(move.from_pos)
        if not piece or piece.color != self.state.turn:
            return False
        target_piece = self.state.board.get(move.to_pos)
        if target_piece and target_piece.color == piece.color:
            return False
        if not self._is_path_clear(move):
            return False
        
        captured = self.state.board.get(move.to_pos)
        self.state.board.set(move.from_pos, None)
        self.state.board.set(move.to_pos, piece)
        
        if piece.type == PieceType.KING:
            if piece.color == Color.WHITE:
                self.state.castling_rights.white_kingside = False
                self.state.castling_rights.white_queenside = False
            else:
                self.state.castling_rights.black_kingside = False
                self.state.castling_rights.black_queenside = False
        
        if piece.type == PieceType.ROOK:
            self._update_rook_castling(piece.color, move.from_pos)
        if captured and captured.type == PieceType.ROOK:
            self._update_rook_castling(captured.color, move.to_pos)
        
        self.state.move_history.append(move)
        self.state.turn = Color.BLACK if self.state.turn == Color.WHITE else Color.WHITE
        return True
    
    def _update_rook_castling(self, color, pos):
        """Update castling rights for rook movement/capture."""
        if color == Color.WHITE:
            if pos.file == 0 and pos.rank == 0:
                self.state.castling_rights.white_queenside = False
            elif pos.file == 7 and pos.rank == 0:
                self.state.castling_rights.white_kingside = False
        else:
            if pos.file == 0 and pos.rank == 7:
                self.state.castling_rights.black_queenside = False
            elif pos.file == 7 and pos.rank == 7:
                self.state.castling_rights.black_kingside = False
    
    def _is_path_clear(self, move: Move) -> bool:
        piece = self.state.board.get(move.from_pos)
        if not piece or piece.type in (PieceType.KNIGHT, PieceType.KING):
            return False if not piece else True
        
        dr, dc = move.to_pos.rank - move.from_pos.rank, move.to_pos.file - move.from_pos.file
        if dr == 0 and dc == 0:
            return False
        
        dr_sign = 1 if dr > 0 else (-1 if dr < 0 else 0)
        dc_sign = 1 if dc > 0 else (-1 if dc < 0 else 0)
        
        r, c = move.from_pos.rank + dr_sign, move.from_pos.file + dc_sign
        while (r, c) != (move.to_pos.rank, move.to_pos.file):
            if self.state.board.get(Position(file=c, rank=r)) is not None:
                return False
            r += dr_sign
            c += dc_sign
        return True
    
    def is_check(self, color: Color) -> bool:
        """Check if the given color's king is in check."""
        if not self.state:
            return False
        
        king_pos = self._find_king(color)
        if not king_pos:
            return False
        
        enemy_color = Color.BLACK if color == Color.WHITE else Color.WHITE
        for file in range(8):
            for rank in range(8):
                piece = self.state.board.get(Position(file=file, rank=rank))
                if piece and piece.color == enemy_color:
                    if self._can_attack(piece, Position(file=file, rank=rank), king_pos):
                        return True
        return False
    
    def _find_king(self, color: Color):
        for f in range(8):
            for r in range(8):
                p = self.state.board.get(Position(file=f, rank=r))
                if p and p.type == PieceType.KING and p.color == color:
                    return Position(file=f, rank=r)
        return None
    
    def _can_attack(self, piece, from_pos: 'Position', to_pos: 'Position') -> bool:
        """Check if a piece can attack the target square."""
        if piece.type == "PAWN":
            direction = 1 if piece.color == "WHITE" else -1
            return (to_pos.rank == from_pos.rank + direction and 
                   abs(to_pos.file - from_pos.file) == 1)
        
        if piece.type == "KNIGHT":
            dr = abs(to_pos.rank - from_pos.rank)
            dc = abs(to_pos.file - from_pos.file)
            return (dr == 2 and dc == 1) or (dr == 1 and dc == 2)
        
        if piece.type == "KING":
            dr = abs(to_pos.rank - from_pos.rank)
            dc = abs(to_pos.file - from_pos.file)
            return dr <= 1 and dc <= 1
        
        if piece.type in ("ROOK", "BISHOP", "QUEEN"):
            dr = to_pos.rank - from_pos.rank
            dc = to_pos.file - from_pos.file
            
            if piece.type == "ROOK":
                if dr != 0 and dc != 0:
                    return False
            elif piece.type == "BISHOP":
                if abs(dr) != abs(dc):
                    return False
            elif piece.type == "QUEEN":
                if dr != 0 and dc != 0 and abs(dr) != abs(dc):
                    return False
            
            if dr != 0:
                dr = 1 if dr > 0 else -1
            if dc != 0:
                dc = 1 if dc > 0 else -1
            
            r, c = from_pos.rank + dr, from_pos.file + dc
            while (r, c) != (to_pos.rank, to_pos.file):
                if self.state.board.get(Position(file=c, rank=r)) is not None:
                    return False
                r += dr
                c += dc
            return True
        return False
    
    def get_legal_moves(self) -> list:
        """Get all legal moves for the current turn."""
        if not self.state:
            return []
        
        moves = []
        for file in range(8):
            for rank in range(8):
                piece = self.state.board.get(Position(file=file, rank=rank))
                if piece and piece.color == self.state.turn:
                    potential = self._get_potential_moves(piece, Position(file=file, rank=rank))
                    for move in potential:
                        if self._move_doesnt_leave_king_in_check(move):
                            moves.append(move)
        return moves
    
    def _get_potential_moves(self, piece, from_pos: 'Position') -> list:
        """Get all potential moves for a piece without checking check."""
        moves = []
        
        if piece.type == PieceType.PAWN:
            direction = 1 if piece.color == Color.WHITE else -1
            to_pos = Position(file=from_pos.file, rank=from_pos.rank + direction)
            if self._is_on_board(to_pos) and self.state.board.get(to_pos) is None:
                moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
                if ((piece.color == Color.WHITE and from_pos.rank == 1) or
                    (piece.color == Color.BLACK and from_pos.rank == 6)):
                    to_pos = Position(file=from_pos.file, rank=from_pos.rank + 2 * direction)
                    if self.state.board.get(to_pos) is None:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
            
            for df in [-1, 1]:
                to_pos = Position(file=from_pos.file + df, rank=from_pos.rank + direction)
                if self._is_on_board(to_pos):
                    target = self.state.board.get(to_pos)
                    if target and target.color != piece.color:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
        
        elif piece.type == PieceType.KNIGHT:
            offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), 
                       (1, -2), (1, 2), (2, -1), (2, 1)]
            for dr, dc in offsets:
                to_pos = Position(file=from_pos.file + dc, rank=from_pos.rank + dr)
                if self._is_on_board(to_pos):
                    target = self.state.board.get(to_pos)
                    if target is None or target.color != piece.color:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
        
        elif piece.type == PieceType.BISHOP:
            for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                to_pos = Position(file=from_pos.file + dc, rank=from_pos.rank + dr)
                while self._is_on_board(to_pos):
                    target = self.state.board.get(to_pos)
                    if target is None:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
                    elif target.color != piece.color:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
                        break
                    else:
                        break
                    to_pos = Position(file=to_pos.file + dc, rank=to_pos.rank + dr)
        
        elif piece.type == PieceType.ROOK:
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                to_pos = Position(file=from_pos.file + dc, rank=from_pos.rank + dr)
                while self._is_on_board(to_pos):
                    target = self.state.board.get(to_pos)
                    if target is None:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
                    elif target.color != piece.color:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
                        break
                    else:
                        break
                    to_pos = Position(file=to_pos.file + dc, rank=to_pos.rank + dr)
        
        elif piece.type == PieceType.QUEEN:
            for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1), 
                           (-1, 0), (1, 0), (0, -1), (0, 1)]:
                to_pos = Position(file=from_pos.file + dc, rank=from_pos.rank + dr)
                while self._is_on_board(to_pos):
                    target = self.state.board.get(to_pos)
                    if target is None:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
                    elif target.color != piece.color:
                        moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
                        break
                    else:
                        break
                    to_pos = Position(file=to_pos.file + dc, rank=to_pos.rank + dr)
        
        elif piece.type == PieceType.KING:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    to_pos = Position(file=from_pos.file + dc, rank=from_pos.rank + dr)
                    if self._is_on_board(to_pos):
                        target = self.state.board.get(to_pos)
                        if target is None or target.color != piece.color:
                            moves.append(Move(from_pos=from_pos, to_pos=to_pos, move_type=MoveType.NORMAL))
        
        return moves
    
    def _is_on_board(self, pos: 'Position') -> bool:
        """Check if position is on the board."""
        return 0 <= pos.file < 8 and 0 <= pos.rank < 8
    
    def _move_doesnt_leave_king_in_check(self, move: Move) -> bool:
        """Check if making a move leaves the king in check."""
        piece = self.state.board.get(move.from_pos)
        captured = self.state.board.get(move.to_pos)
        self.state.board.set(move.from_pos, None)
        self.state.board.set(move.to_pos, piece)
        is_in_check = self.is_check(self.state.turn)
        self.state.board.set(move.from_pos, piece)
        self.state.board.set(move.to_pos, captured)
        return not is_in_check
    
    def is_checkmate(self) -> bool:
        """Check if current player is in checkmate."""
        if not self.state or not self.is_check(self.state.turn):
            return False
        return len(self.get_legal_moves()) == 0
    
    def is_stalemate(self) -> bool:
        """Check if current player is in stalemate."""
        return bool(self.state and not self.is_check(self.state.turn) and len(self.get_legal_moves()) == 0)
