import chess
import chess.pgn
import random
import csv
import os
from tqdm import tqdm

# Settings
NUM_POSITIONS = 10000
OUTPUT_FILE = "../outputs/positions.csv"

# Opening book (Simulate beginning with somewhat realistic positions)
OPENING_MOVES = [
    "e4", "e5", "Nf3", "Nc6", "Bb5",  # Ruy Lopez
    "d4", "d5", "c4",                 # Queen's Gambit
    "Nf3", "d5", "g3", "c5",          # King's Indian Attack
    "e4", "c5", "Nf3", "d6", "d4",    # Sicilian
]

def generate_random_game():
    board = chess.Board()
    game_length = random.randint(5, 40)

    for _ in range(game_length):
        if board.is_game_over():
            break
        move = random.choice(list(board.legal_moves))
        board.push(move)

    return board.fen()

def generate_opening_position():
    board = chess.Board()
    move_count = random.randint(2, len(OPENING_MOVES))
    for i in range(move_count):
        try:
            move = board.parse_san(OPENING_MOVES[i])
            board.push(move)
        except Exception:
            break

    return board.fen()

def generate_puzzle_position():
    board = chess.Board()
    game_length = random.randint(10, 30)
    for _ in range(game_length):
        if board.is_game_over():
            break
        move = random.choice(list(board.legal_moves))
        board.push(move)

    return board.fen()

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["id", "fen", "type"])

        for i in tqdm(range(NUM_POSITIONS)):
            kind = random.choice(["random_game", "opening", "puzzle"])

            if kind == "random_game":
                fen = generate_random_game()
            elif kind == "opening":
                fen = generate_opening_position()
            else:
                fen = generate_puzzle_position()

            writer.writerow([i, fen, kind])

    print(f"\nGenerated {NUM_POSITIONS} positions -> {OUTPUT_FILE}")
