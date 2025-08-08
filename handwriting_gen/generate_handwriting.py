import io
import random
import copy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from perlin_noise import PerlinNoise
import time
import os

# --- Configuration ---
FONT_PATH = 'handwriting.ttf'
OUTPUT_IMAGE_PATH = 'handwriting_output_randomized.png'
TEXT_FILE_PATH = 'text.txt'

# --- Quality and Scaling ---
SCALE_FACTOR = 2 

# --- Image and Font Settings (Now Scaled) ---
IMAGE_WIDTH = 1200 * SCALE_FACTOR
IMAGE_HEIGHT = 800 * SCALE_FACTOR
BACKGROUND_COLOR = 'white'
TEXT_COLOR = 'black'
FONT_SIZE = 40 * SCALE_FACTOR
LINE_HEIGHT_FACTOR = 1.4

# --- Distortion Settings (Amplified and Scaled) ---
# This can be set much higher for a dramatic effect
DISTORTION_AMOUNT = 59.0 * SCALE_FACTOR 
BASELINE_WANDER = 1.0 * SCALE_FACTOR    
DISTORTION_DETAIL = 1 

def create_handwriting_image(text_path, font_path, output_path):
    """
    Generates a high-quality image with text where each character is uniquely
    and naturally distorted using a new, random Perlin noise field for each character.
    """
    print("🚀 Starting Hyper-Realistic Handwriting Generation Script...")
    time.sleep(0.5)

    print(f"\n📖 Reading text from '{text_path}'...")
    try:
        with open(text_path, 'r', encoding='utf-8') as f:
            text = f.read()
        print("   ✅ Text loaded successfully.")
    except FileNotFoundError:
        print(f"   ❌ ERROR: The file '{text_path}' was not found.")
        return
    except Exception as e:
        print(f"   ❌ ERROR: Could not read the text file: {e}")
        return

    print("\n🔍 Loading font file...")
    try:
        base_font = TTFont(font_path)
        print(f"   ✅ Font '{font_path}' loaded successfully.")
    except Exception as e:
        print(f"   ❌ ERROR: Could not load the font file at '{font_path}': {e}")
        return
    time.sleep(0.5)

    print(f"\n🎨 Creating a new blank image ({IMAGE_WIDTH}x{IMAGE_HEIGHT})...")
    image = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(image)
    print("   ✅ Blank canvas is ready.")
    time.sleep(0.5)

    print("\n✍️  Processing text... A new distortion field will be created for EACH character.")

    cmap = base_font.getBestCmap()
    glyf_table = base_font['glyf']

    char_count = 0
    margin = 40 * SCALE_FACTOR
    x, y = margin, margin
    line_height = FONT_SIZE * LINE_HEIGHT_FACTOR

    for char in text:
        if char == '\n':
            y += line_height
            x = margin
            continue
        if char == ' ':
            x += FONT_SIZE // 2
            continue

        char_code = ord(char)
        if char_code not in cmap:
            x += FONT_SIZE // 2
            continue

        char_count += 1
        glyph_name = cmap[char_code]
        original_glyph = glyf_table[glyph_name]

        if hasattr(original_glyph, 'coordinates'):
            distorted_glyph = copy.deepcopy(original_glyph)
            coords = distorted_glyph.coordinates

            if not coords:
                pillow_font = ImageFont.truetype(font_path, FONT_SIZE)
            else:
                # --- KEY CHANGE IS HERE ---
                # A new, random noise field is created FOR EVERY CHARACTER.
                noise_x = PerlinNoise(octaves=DISTORTION_DETAIL, seed=random.randint(1, 100000))
                noise_y = PerlinNoise(octaves=DISTORTION_DETAIL, seed=random.randint(1, 100000))

                x_coords, y_coords = zip(*coords)
                min_x, max_x = min(x_coords), max(x_coords)
                min_y, max_y = min(y_coords), max(y_coords)
                width = max_x - min_x if max_x > min_x else 1
                height = max_y - min_y if max_y > min_y else 1

                for i in range(len(coords)):
                    original_x, original_y = coords[i]
                    norm_x = (original_x - min_x) / width
                    norm_y = (original_y - min_y) / height
                    
                    offset_x = noise_x([norm_x, norm_y])
                    offset_y = noise_y([norm_x, norm_y])
                    
                    new_x = original_x + offset_x * DISTORTION_AMOUNT
                    new_y = original_y + offset_y * DISTORTION_AMOUNT
                    
                    coords[i] = (new_x, new_y)

                temp_font_obj = copy.deepcopy(base_font)
                temp_font_obj['glyf'][glyph_name] = distorted_glyph

                temp_font_stream = io.BytesIO()
                temp_font_obj.save(temp_font_stream)
                temp_font_stream.seek(0)
                pillow_font = ImageFont.truetype(temp_font_stream, FONT_SIZE)
        else:
            pillow_font = ImageFont.truetype(font_path, FONT_SIZE)

        vertical_offset = random.uniform(-BASELINE_WANDER, BASELINE_WANDER)
        draw.text((x, y + vertical_offset), char, font=pillow_font, fill=TEXT_COLOR)

        char_width = draw.textlength(char, font=pillow_font)
        x += char_width
    
    print(f"\n   ✅ All {char_count} characters processed and drawn.")
    time.sleep(0.5)

    print(f"\n💾 Saving the final image to '{output_path}'...")
    try:
        image.save(output_path)
        print("   ✅ Image saved successfully.")
    except Exception as e:
        print(f"   ❌ ERROR: Could not save the image: {e}")
        return

    print("\n✨ Success! Your unique handwriting image has been created. ✨")
    print("   Run the script again for a completely new result!")


if __name__ == "__main__":
    if not os.path.exists(TEXT_FILE_PATH):
        print(f"'{TEXT_FILE_PATH}' not found. Creating a sample file.")
        with open(TEXT_FILE_PATH, 'w', encoding='utf-8') as f:
            f.write("Every time you run this script, the result will be completely different.\n")
            f.write("Each letter gets its own unique, random distortion.")
    
    if not os.path.exists(FONT_PATH):
         print(f"   ❌ FATAL ERROR: The font file '{FONT_PATH}' was not found.")
         print(f"         Please place a TrueType Font file with this name in the same directory.")
    else:
        create_handwriting_image(TEXT_FILE_PATH, FONT_PATH, OUTPUT_IMAGE_PATH)
