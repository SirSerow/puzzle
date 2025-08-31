#!/usr/bin/env python3
"""
Example usage of the ImageCutter class.
This script demonstrates how to use the ImageCutter to cut an image into pieces.
"""

import os
import sys
import math
from src.image_processing.exceptions import ImageNotFoundError, InvalidPiecesError

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.image_processing.cut_image import ImageCutter


def main():
    """Main function demonstrating ImageCutter usage."""

    # Create a test image first
    test_image_path = "example_image.png"
    print(f"Creating test image: {test_image_path}")
    ImageCutter.create_test_image(400, 400, test_image_path)

    # Create output directory
    output_dir = "puzzle_pieces"
    os.makedirs(output_dir, exist_ok=True)

    num_pieces = 90

    # Cut image into pieces
    print(f"Cutting image into {num_pieces} pieces...")
    try:
        cutter = ImageCutter(test_image_path, num_pieces, output_dir)
    except InvalidPiecesError as e:
        print(f"Error: {e}")
        print("Rounding number of pieces to nearest perfect square...")
        # Round to nearest perfect square
        nearest_square = round(math.sqrt(num_pieces)) ** 2
        cutter = ImageCutter(test_image_path, nearest_square, output_dir)

    # Get piece dimensions
    piece_width, piece_height = cutter.get_piece_dimensions()
    print(f"Each piece will be {piece_width}x{piece_height} pixels")
    print(f"Grid size: {cutter.get_grid_size()}x{cutter.get_grid_size()}")

    # Cut the image
    filenames = cutter.cut_image()

    print(f"\nSuccessfully created {len(filenames)} pieces:")
    for i, filename in enumerate(filenames, 1):
        print(f"  {i}. {filename}")

    print(f"\nAll pieces saved in: {output_dir}")
    print("The pieces have been shuffled and given random names!")


if __name__ == "__main__":
    main()
