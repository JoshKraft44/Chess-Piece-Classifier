# Fenify - Data & Training

Synthetic data generation and model training for [Fenify](https://github.com/JoshKraft44/FenifyiOS), an iOS app that uses computer vision to convert chess board photos into interactive positions for analysis with Stockfish.

This pipeline produces the TensorFlow Lite model that powers 2D on-device piece recognition, classifying each of the 64 squares on a chessboard into one of 13 classes (6 white pieces, 6 black pieces, or empty).

## Pipeline

All scripts live in `scripts/` and use relative paths, so they should be run from that directory. They're meant to be run in order:

```
1. generate_positions.py        Generate 10,000 random chess positions (FENs)
2. render_board.py              Render each FEN onto board textures with piece icons
3. brightness_contrast.py       Augment a subset with brightness/contrast variation
4. make_manifest.py             Build a manifest CSV linking every image to its FEN
5. extract_square_labels.py     Slice each board into 64 squares, label by piece
6. train_and_export_tflite.py   Train MobileNetV2 and export to TFLite
```

## Scripts

`generate_positions.py` - Generates 10,000 chess positions as FEN strings using python-chess. Positions are sampled from three categories: random games (5-40 random legal moves from the start), partial opening sequences (Ruy Lopez, Queen's Gambit, Sicilian, etc.), and puzzle-like mid-game positions (10-30 random moves). Outputs to `outputs/positions.csv`.

`render_board.py` - Renders each FEN as a board image by compositing a randomly selected board texture (11 backgrounds), piece icon style (39 SVG sets, rendered via CairoSVG), and resolution (480, 720, or 1080px). Each position produces two images, one with coordinate labels and one without. Outputs to `boards_with_coordinates/` and `boards_no_coordinates/`, roughly 16,688 images each.

`brightness_contrast.py` - Samples 2,500 images from the rendered boards and applies random brightness/contrast adjustments (plus/minus 10%) for extra visual diversity. Outputs to `boards_brightness_augmented/`.

`make_manifest.py` - Scans all three image folders and builds a single manifest CSV that maps every board image back to its FEN, resolution, and metadata (coordinate overlay, augmentation flag). Outputs to `outputs/manifest.csv`, around 35,876 entries.

`extract_square_labels.py` - Slices each board image into 64 individual square crops (resized to 64x64px) and sorts them into class folders by piece label. Empty squares are downsampled to ~1/30 and pawns to ~1/3 to reduce class imbalance. Outputs to `squares_dataset/` with subfolders for each class (wK, wQ, wR, wB, wN, wP, bK, bQ, bR, bB, bN, bP, empty), around 525,440 labeled squares total.

`train_and_export_tflite.py` - Trains MobileNetV2 in TensorFlow/Keras and exports directly to TFLite for deployment in the iOS app. Fine-tunes the full model (not a frozen backbone), normalizes inputs to [-1, 1], and applies default TFLite quantization. Batch size 64, learning rate 1e-4, 10 epochs. Outputs to `outputs/piece_classifier_tflite_model.tflite`.


## Dependencies

Python 3.10+, python-chess, Pillow, CairoSVG, TensorFlow, pandas, tqdm

I sourced the chess piece icons from: https://github.com/lichess-org/lila/tree/master/public/piece. 
Board images were collected from various public sources. 
