import os
import random
from PIL import Image, ImageEnhance
from tqdm import tqdm

# Folders
INPUT_FOLDERS = [
    "../boards_with_coordinates",
    "../boards_no_coordinates"
]
OUTPUT_FOLDER = "../boards_brightness_augmented"

# total augmented images
TARGET_TOTAL = 2500

# Augmentation params
BRIGHTNESS_RANGE = (0.9, 1.1)  # ±10%
CONTRAST_RANGE = (0.9, 1.1)    # ±10%

# Main
if __name__ == "__main__":
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    input_images = []
    for folder in INPUT_FOLDERS:
        files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        input_images.extend(files)

    print(f"Found {len(input_images)} total input images")

    sampled_images = random.sample(input_images, min(TARGET_TOTAL, len(input_images)))
    print(f"Sampling {len(sampled_images)} images to augment")

    for img_path in tqdm(sampled_images):
        img = Image.open(img_path).convert("RGB")
        fname = os.path.basename(img_path)
        fname_base = os.path.splitext(fname)[0]

        brightness_factor = random.uniform(*BRIGHTNESS_RANGE)
        contrast_factor = random.uniform(*CONTRAST_RANGE)

        enhancer_b = ImageEnhance.Brightness(img)
        img_b = enhancer_b.enhance(brightness_factor)

        enhancer_c = ImageEnhance.Contrast(img_b)
        img_bc = enhancer_c.enhance(contrast_factor)

        out_name = f"{fname_base}_aug.png"
        out_path = os.path.join(OUTPUT_FOLDER, out_name)
        img_bc.save(out_path)

    print(f"Brightness/contrast changes finished - Saved {len(sampled_images)} images to {OUTPUT_FOLDER}")
