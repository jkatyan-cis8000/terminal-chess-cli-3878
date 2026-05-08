"""
Configuration constants for chess.

This module contains board dimensions and other static configuration.
"""

# Board dimensions
BOARD_SIZE = 8
RANKS = 8
FILES = 8

# Initial setup configuration
INITIAL_PAWN_RANK_WHITE = 1  # Rank index for white pawns (rank 2)
INITIAL_PAWN_RANK_BLACK = 6  # Rank index for black pawns (rank 7)
INITIAL_BACK_RANK_WHITE = 0  # Rank index for white back rank (rank 1)
INITIAL_BACK_RANK_BLACK = 7  # Rank index for black back rank (rank 8)

# File indices (0-7 map to a-h)
FILES_MAP = {
    'a': 0, 'b': 1, 'c': 2, 'd': 3,
    'e': 4, 'f': 5, 'g': 6, 'h': 7
}
FILES_MAP_REVERSE = {v: k for k, v in FILES_MAP.items()}

# Promotion ranks
PROMOTION_RANK_WHITE = 7  # White pawn promotes at rank 8
PROMOTION_RANK_BLACK = 0  # Black pawn promotes at rank 1

# En passant setup
EN_PASSANT_RANK_WHITE = 4  # White pawn can be captured en passant at rank 5
EN_PASSANT_RANK_BLACK = 3  # Black pawn can be captured en passant at rank 4

# Castling setup
KING_START_WHITE = 4  # e1
KING_START_BLACK = 4  # e8
ROOK_START_WHITE_KINGSIDE = 7  # h1
ROOK_START_WHITE_QUEENSIDE = 0  # a1
ROOK_START_BLACK_KINGSIDE = 7  # h8
ROOK_START_BLACK_QUEENSIDE = 0  # a8
