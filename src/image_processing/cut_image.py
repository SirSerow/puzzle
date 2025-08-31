import os
import random
import string
import math
from PIL import Image
from typing import Tuple, List
from datetime import datetime

from .exceptions import InvalidPiecesError, ImageNotFoundError


class ImageCutter:
    """
    A class responsible for cutting an image into multiple equal pieces.
    The pieces are shuffled and saved with random names.
    """

    def __init__(self, input_image_path: str, num_pieces: int, output_directory: str):
        """
        Initialize the ImageCutter.

        Args:
            input_image_path (str): Path to the input image
            num_pieces (int): Number of pieces to cut the image into (must be a perfect square)
            output_directory (str): Directory where the pieces will be saved
        """
        self.input_image_path = input_image_path
        self.num_pieces = num_pieces
        self.output_directory = output_directory

        # Create a subdirectory for the input image same name as image file
        current_datetime = datetime.now().strftime("%y%m%d_%H%M%S")
        self.input_subdirectory = os.path.join(
            output_directory,
            f"{current_datetime}_{os.path.splitext(os.path.basename(input_image_path))[0]}",
        )
        os.makedirs(self.input_subdirectory, exist_ok=True)
        self.output_directory = self.input_subdirectory

        # Validate inputs
        self._validate_inputs()

        # Calculate grid dimensions
        self.grid_size = int(math.sqrt(num_pieces))
        if self.grid_size * self.grid_size != num_pieces:
            raise InvalidPiecesError(num_pieces)

    def _validate_inputs(self):
        """Validate the input parameters."""
        if not os.path.exists(self.input_image_path):
            raise ImageNotFoundError(self.input_image_path)

        if self.num_pieces <= 0:
            raise InvalidPiecesError(self.num_pieces)

        if not os.path.exists(self.output_directory):
            os.makedirs(self.output_directory, exist_ok=True)

    def _generate_random_filename(self, extension: str = ".png") -> str:
        """Generate a random filename."""
        random_name = "".join(
            random.choices(string.ascii_lowercase + string.digits, k=8)
        )
        return f"piece_{random_name}{extension}"

    def _ensure_unique_filename(self, filename: str) -> str:
        """Ensure the filename is unique in the output directory."""
        base_name, extension = os.path.splitext(filename)
        counter = 1
        unique_filename = filename

        while os.path.exists(os.path.join(self.output_directory, unique_filename)):
            unique_filename = f"{base_name}_{counter}{extension}"
            counter += 1

        return unique_filename

    def cut_image(self) -> List[str]:
        """
        Cut the image into pieces and save them with random names.

        Returns:
            List[str]: List of filenames of the created pieces
        """
        # Load the image
        with Image.open(self.input_image_path) as img:
            # Convert to RGB if necessary
            if img.mode != "RGB":
                img = img.convert("RGB")

            width, height = img.size

            # Calculate piece dimensions
            piece_width = width // self.grid_size
            piece_height = height // self.grid_size

            pieces = []
            piece_info = []

            # Cut the image into pieces
            for row in range(self.grid_size):
                for col in range(self.grid_size):
                    # Calculate crop box
                    left = col * piece_width
                    top = row * piece_height
                    right = left + piece_width
                    bottom = top + piece_height

                    # Crop the piece
                    piece = img.crop((left, top, right, bottom))
                    piece_info.append(
                        {
                            "piece": piece,
                            "original_position": (row, col),
                            "crop_box": (left, top, right, bottom),
                        }
                    )

            # Shuffle the pieces
            random.shuffle(piece_info)

            # Save pieces with random names
            saved_filenames = []
            for piece_data in piece_info:
                # Generate unique random filename
                filename = self._generate_random_filename()
                filename = self._ensure_unique_filename(filename)

                # Save the piece
                output_path = os.path.join(self.output_directory, filename)
                piece_data["piece"].save(output_path)

                saved_filenames.append(filename)

            return saved_filenames

    def get_piece_dimensions(self) -> Tuple[int, int]:
        """
        Get the dimensions of each piece.

        Returns:
            Tuple[int, int]: (width, height) of each piece
        """
        with Image.open(self.input_image_path) as img:
            width, height = img.size
            piece_width = width // self.grid_size
            piece_height = height // self.grid_size
            return piece_width, piece_height

    def get_grid_size(self) -> int:
        """
        Get the grid size (sqrt of number of pieces).

        Returns:
            int: Grid size
        """
        return self.grid_size

    @staticmethod
    def create_test_image(
        width: int = 400, height: int = 400, output_path: str = "test_image.png"
    ):
        """
        Create a test image with a grid pattern for testing purposes.

        Args:
            width (int): Image width
            height (int): Image height
            output_path (str): Path to save the test image
        """
        # Create a new image with RGB mode
        img = Image.new("RGB", (width, height), color="white")

        # Draw a simple grid pattern
        import numpy as np

        pixels = np.array(img)

        # Add vertical lines
        for x in range(0, width, 50):
            if x < width:
                pixels[:, x] = [0, 0, 0]  # Black lines

        # Add horizontal lines
        for y in range(0, height, 50):
            if y < height:
                pixels[y, :] = [0, 0, 0]  # Black lines

        # Add some colored squares
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
        for i, color in enumerate(colors):
            start_x = (i % 2) * 200 + 25
            start_y = (i // 2) * 200 + 25
            end_x = min(start_x + 150, width)
            end_y = min(start_y + 150, height)
            pixels[start_y:end_y, start_x:end_x] = color

        # Convert back to PIL Image and save
        result_img = Image.fromarray(pixels)
        result_img.save(output_path)
        return output_path
