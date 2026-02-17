import os
os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = "/opt/homebrew/lib"

import chess
import csv
import random
import cairosvg
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from tqdm import tqdm

# Paths
POSITIONS_FILE = "../outputs/positions.csv"
BOARD_FOLDER = "../textures/"
PIECE_FOLDER = "../icons/"

OUTPUT_FOLDER_WITH = "../boards_with_coordinates/"
OUTPUT_FOLDER_NO = "../boards_no_coordinates/"

# Resolutions
OUTPUT_SIZES = [480, 720, 1080]

# Font for coordinates
FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

# Load board backgrounds
board_files = [f for f in os.listdir(BOARD_FOLDER) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
print(f"Found board files: {board_files}")

if not board_files:
    print("error: No board backgrounds")
    exit(1)

# Load piece styles
piece_styles = [d for d in os.listdir(PIECE_FOLDER) if os.path.isdir(os.path.join(PIECE_FOLDER, d))]
print(f"Found piece styles: {piece_styles}")

# Fallback piece filename map
FEN_SYMBOL_TO_FILENAME = {
    'P': 'P.svg', 'N': 'N.svg', 'B': 'B.svg', 'R': 'R.svg', 'Q': 'Q.svg', 'K': 'K.svg',
    'p': 'p.svg', 'n': 'n.svg', 'b': 'b.svg', 'r': 'r.svg', 'q': 'q.svg', 'k': 'k.svg',
}

def resolve_piece_filename(style_path, piece):
    symbol = piece.symbol()
    test_files = []

    # Try common conventions:
    test_files.append(FEN_SYMBOL_TO_FILENAME[symbol])  # P.svg
    color = 'w' if piece.color == chess.WHITE else 'b'
    test_files.append(f"{color}{symbol.upper()}.svg")  # wP.svg
    test_files.append(f"{symbol.upper()}_{color}.svg")  # P_w.svg
    test_files.append(f"{symbol.lower()}.svg")  # p.svg
    test_files.append(f"{symbol.upper()}.svg")  # P.svg again fallback

    # Try each possible filename
    for f in test_files:
        full_path = os.path.join(style_path, f)
        if os.path.isfile(full_path):
            return full_path

    # Could not find file
    return None

# Main
if __name__ == "__main__":
    os.makedirs(OUTPUT_FOLDER_WITH, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER_NO, exist_ok=True)

    with open(POSITIONS_FILE, "r") as csvfile:
        reader = csv.DictReader(csvfile)
        positions = [row for row in reader]

    print(f"Loaded {len(positions)} positions")

    for row in tqdm(positions):
        fen = row["fen"]
        board = chess.Board(fen)

        # random board
        board_file = random.choice(board_files)
        board_img = Image.open(os.path.join(BOARD_FOLDER, board_file)).convert("RGBA")

        target_size = random.choice(OUTPUT_SIZES)
        board_img = board_img.resize((target_size, target_size), Image.LANCZOS)
        square_size = board_img.size[0] // 8

        #  Random piece style
        style = random.choice(piece_styles)
        style_path = os.path.join(PIECE_FOLDER, style)

        style_failed = False

        # Draw pieces
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                piece_svg_path = resolve_piece_filename(style_path, piece)
                if not piece_svg_path:
                    print(f"Missing piece file for {piece.symbol()} in style '{style}'.")
                    style_failed = True
                    break  # Skip this style

                try:
                    png_bytes = cairosvg.svg2png(url=piece_svg_path, output_width=square_size, output_height=square_size)
                    piece_img = Image.open(BytesIO(png_bytes)).convert("RGBA")
                except Exception as e:
                    print(f" Error - Failed to render piece {piece.symbol()} from {piece_svg_path}: {e}")
                    style_failed = True
                    break

                file = chess.square_file(square)
                rank = chess.square_rank(square)
                x = file * square_size
                y = (7 - rank) * square_size

                board_img.paste(piece_img, (x, y), piece_img)

        if style_failed:
            continue  # Skip saving if failed

        # Save with coordinates
        img_with = board_img.copy()
        draw = ImageDraw.Draw(img_with)
        font_size = square_size // 5
        font = ImageFont.truetype(FONT_PATH, font_size)

        # Files (a-h)
        for i in range(8):
            text = "abcdefgh"[i]
            bbox = draw.textbbox((0, 0), text, font=font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            x = i * square_size + square_size // 2 - w // 2
            y = board_img.size[1] - font_size - 5
            draw.text((x, y), text, fill="black", font=font)

        # Ranks (1-8)
        for i in range(8):
            text = str(8 - i)
            bbox = draw.textbbox((0, 0), text, font=font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]

            x = 5
            y = i * square_size + square_size // 2 - h // 2
            draw.text((x, y), text, fill="black", font=font)

        # Save
        id_str = row["id"]
        size_str = str(target_size)

        img_with.save(os.path.join(OUTPUT_FOLDER_WITH, f"board_{id_str}_{size_str}_with.png"))
        board_img.save(os.path.join(OUTPUT_FOLDER_NO, f"board_{id_str}_{size_str}_no.png"))

    print("Done rendering boards")
