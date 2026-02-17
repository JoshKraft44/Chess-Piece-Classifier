import os
import csv
import re
from tqdm import tqdm
from PIL import Image
import chess
import random

# Inputs
MANIFEST_FILE = "../outputs/manifest.csv"

# Output folders
SQUARES_FOLDER = "../squares_dataset"
LABEL_CSV = "../outputs/squares_labels.csv"

# Target crop size
CROP_SIZE = 64

# Class mapping
LABELS = ['empty', 'wP', 'wN', 'wB', 'wR', 'wQ', 'wK',
          'bP', 'bN', 'bB', 'bR', 'bQ', 'bK']

def fen_to_square_labels(fen):
    board = chess.Board(fen)
    squares = []
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            symbol = piece.symbol()
            if symbol.isupper():
                label = f"w{symbol}"
            else:
                label = f"b{symbol.upper()}"
        else:
            label = 'empty'
        squares.append(label)
    return squares


# Main
if __name__ == "__main__":
    os.makedirs(SQUARES_FOLDER, exist_ok=True)
    for label in LABELS:
        os.makedirs(os.path.join(SQUARES_FOLDER, label), exist_ok=True)

    # Load manifest
    rows = []
    with open(MANIFEST_FILE, "r") as csvfile:
        reader = csv.DictReader(csvfile)
        rows = list(reader)

    print(f"Loaded {len(rows)} board images from manifest")

    out_rows = []

    for row in tqdm(rows):
        img_path = row["image_path"]
        fen = row["fen"]
        resolution = int(row["resolution"])

        try:
            img = Image.open(img_path).convert("RGB")
        except Exception as e:
            print(f"Failed to open image: {img_path} → {e}")
            continue

        square_size = resolution // 8
        if square_size < CROP_SIZE:
            print(f"Skipped - Image too small for {CROP_SIZE} crops: {img_path}")
            continue

        square_labels = fen_to_square_labels(fen)

        for i, square in enumerate(chess.SQUARES):
            file = chess.square_file(square)
            rank = chess.square_rank(square)

            x = file * square_size
            y = (7 - rank) * square_size

            square_crop = img.crop((x, y, x + square_size, y + square_size))
            square_crop = square_crop.resize((CROP_SIZE, CROP_SIZE), Image.LANCZOS)

            label = square_labels[i]

            # Skip most empty squares to reduce overrepresentation
            if label == "empty" and random.random() > (1/30):
                continue

            if (label == "bP" or label == "wP") and random.random() > (1/3):
                continue

            save_name = f"{os.path.basename(img_path).replace('.png','')}_sq{i}.png"
            save_path = os.path.join(SQUARES_FOLDER, label, save_name)

            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            square_crop.save(save_path)

            out_rows.append({
                "square_image": save_path,
                "label": label
            })

            print(f"Saved square {i} → label: {label}, file: {save_name}")

    # Write labels CSV
    print(f"\nWriting labels CSV: {LABEL_CSV}")
    with open(LABEL_CSV, "w", newline="") as csvfile:
        fieldnames = ["square_image", "label"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"Done - Saved {len(out_rows)} square crops → {SQUARES_FOLDER}")
