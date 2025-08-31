# Image Puzzle Cutter

A Python class for cutting images into multiple equal pieces with random names, perfect for creating puzzle games.

## Features

- Cut any image into a specified number of equal pieces (must be a perfect square)
- Pieces are automatically shuffled and saved with random names
- Supports various image formats (PNG, JPEG, etc.)
- Comprehensive error handling and validation
- Extensive test coverage

## Installation

Install the required dependencies:

```bash
pip install Pillow numpy pytest
```

## Usage

### Basic Example

```python
from src.image_processing.cut_image import ImageCutter

# Create an ImageCutter instance
cutter = ImageCutter(
    input_image_path="my_image.jpg",
    num_pieces=9,  # Must be a perfect square (4, 9, 16, 25, etc.)
    output_directory="puzzle_pieces"
)

# Cut the image and get the list of created piece filenames
piece_filenames = cutter.cut_image()

print(f"Created {len(piece_filenames)} pieces:")
for filename in piece_filenames:
    print(f"  - {filename}")
```

### Advanced Usage

```python
# Get piece dimensions before cutting
piece_width, piece_height = cutter.get_piece_dimensions()
print(f"Each piece will be {piece_width}x{piece_height} pixels")

# Get grid size
grid_size = cutter.get_grid_size()
print(f"Grid: {grid_size}x{grid_size}")

# Create a test image for testing
ImageCutter.create_test_image(400, 400, "test_image.png")
```

## Class Reference

### ImageCutter

#### Constructor

```python
ImageCutter(input_image_path: str, num_pieces: int, output_directory: str)
```

**Parameters:**
- `input_image_path` (str): Path to the input image file
- `num_pieces` (int): Number of pieces to cut the image into (must be a perfect square)
- `output_directory` (str): Directory where the pieces will be saved

**Raises:**
- `FileNotFoundError`: If the input image doesn't exist
- `ValueError`: If num_pieces is not positive or not a perfect square

#### Methods

##### `cut_image() -> List[str]`
Cuts the image into pieces and saves them with random names.

**Returns:** List of filenames of the created pieces

##### `get_piece_dimensions() -> Tuple[int, int]`
Gets the dimensions of each piece.

**Returns:** Tuple of (width, height) for each piece

##### `get_grid_size() -> int`
Gets the grid size (square root of number of pieces).

**Returns:** Grid size as an integer

##### `create_test_image(width: int = 400, height: int = 400, output_path: str = "test_image.png") -> str`
Static method to create a test image with a grid pattern.

**Parameters:**
- `width` (int): Image width (default: 400)
- `height` (int): Image height (default: 400)
- `output_path` (str): Path to save the test image (default: "test_image.png")

**Returns:** Path to the created test image

## Examples

### Cut an image into 4 pieces (2x2 grid)

```python
cutter = ImageCutter("photo.jpg", 4, "output")
pieces = cutter.cut_image()
# Creates 4 pieces in a 2x2 grid
```

### Cut an image into 16 pieces (4x4 grid)

```python
cutter = ImageCutter("photo.jpg", 16, "output")
pieces = cutter.cut_image()
# Creates 16 pieces in a 4x4 grid
```

## Running Tests

Run the comprehensive test suite:

```bash
python -m pytest tests/image/test_cut_image.py -v
```

## Test Coverage

The test suite includes:
- Input validation tests
- Image cutting functionality tests
- File handling tests
- Edge case tests (different image sizes, formats)
- Random filename generation tests
- Grid size validation tests

## File Structure

```
puzzle/
├── src/
│   └── image_processing/
│       ├── __init__.py
│       └── cut_image.py        # Main ImageCutter class
├── tests/
│   └── image/
│       └── test_cut_image.py   # Comprehensive tests
├── example.py                  # Usage example
└── README.md                   # This file
```

## Error Handling

The class provides comprehensive error handling:

- **FileNotFoundError**: Thrown when the input image file doesn't exist
- **ValueError**: Thrown when:
  - Number of pieces is not positive
  - Number of pieces is not a perfect square
- **Automatic directory creation**: Output directory is created if it doesn't exist
- **Unique filename generation**: Ensures no filename collisions in the output directory

## Limitations

- The number of pieces must be a perfect square (4, 9, 16, 25, 36, etc.)
- The image is divided into equal rectangular pieces
- Input images are converted to RGB format for consistency
- Output pieces are always saved as PNG files
