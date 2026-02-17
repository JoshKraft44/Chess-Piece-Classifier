import os
import csv
import re
from tqdm import tqdm

# Folders
INPUT_FOLDERS = [
    "../boards_with_coordinates",
    "../boards_no_coordinates",
    "../boards_brightness_augmented"
]

# Original FENs
POSITIONS_FILE = "../outputs/positions.csv"

# Output
MANIFEST_FILE = "../outputs/manifest.csv"

def parse_filename(fname):
    match = re.match(r"board_(\d+)_(\d+)_?(with|no)?_?(aug\d*)?\.png", fname)
    if match:
        id_, size, coords_flag, aug_flag = match.groups()
        return id_, int(size), coords_flag == "with", bool(aug_flag)
    else:
        return None, None, None, None

if __name__ == "__main__":
    # Load FENs
    fens = {}
    with open(POSITIONS_FILE, "r") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            fens[row["id"]] = row["fen"]

    print(f"Loaded {len(fens)} FEN entries")

    # Scan images
    manifest = []

    for folder in INPUT_FOLDERS:
        files = [f for f in os.listdir(folder) if f.lower().endswith(".png")]
        print(f"Found {len(files)} images in {folder}")

        for f in tqdm(files):
            id_, size, coords_flag, is_aug = parse_filename(f)
            if id_ is None or id_ not in fens:
                print(f"Skipping unparseable or missing FEN image: {f}")
                continue

            entry = {
                "image_path": os.path.join(folder, f),
                "id": id_,
                "fen": fens[id_],
                "resolution": size,
                "with_coordinates": coords_flag,
                "augmented": is_aug
            }
            manifest.append(entry)

    print(f"\nWriting manifest: {len(manifest)} entries → {MANIFEST_FILE}")

    # Write CSV
    with open(MANIFEST_FILE, "w", newline="") as csvfile:
        fieldnames = ["image_path", "id", "fen", "resolution", "with_coordinates", "augmented"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(manifest)

    print("Manifest written!")

