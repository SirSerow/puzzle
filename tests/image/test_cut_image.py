import os
import pytest
import tempfile
import shutil
from PIL import Image
import numpy as np
from src.image_processing.cut_image import ImageCutter
from src.image_processing.exceptions import InvalidPiecesError, ImageNotFoundError


class TestImageCutter:
    """Test cases for the ImageCutter class."""

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for test files."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)

    @pytest.fixture
    def test_image_path(self, temp_dir):
        """Create a test image for testing."""
        image_path = os.path.join(temp_dir, "test_image.png")
        ImageCutter.create_test_image(400, 400, image_path)
        return image_path

    @pytest.fixture
    def output_dir(self, temp_dir):
        """Create an output directory for test pieces."""
        output_dir = os.path.join(temp_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        return output_dir

    def test_init_valid_inputs(self, test_image_path, output_dir):
        """Test ImageCutter initialization with valid inputs."""
        cutter = ImageCutter(test_image_path, 4, output_dir)
        assert cutter.input_image_path == test_image_path
        assert cutter.num_pieces == 4
        # The output_directory is now a subdirectory with timestamp
        assert cutter.output_directory.startswith(output_dir)
        assert cutter.grid_size == 2

    def test_init_invalid_image_path(self, output_dir):
        """Test ImageCutter initialization with invalid image path."""
        with pytest.raises(ImageNotFoundError):
            ImageCutter("nonexistent.png", 4, output_dir)

    def test_init_invalid_num_pieces(self, test_image_path, output_dir):
        """Test ImageCutter initialization with invalid number of pieces."""
        with pytest.raises(
            InvalidPiecesError, match="Number of pieces.*must be positive"
        ):
            ImageCutter(test_image_path, 0, output_dir)

        with pytest.raises(
            InvalidPiecesError, match="Number of pieces.*must be positive"
        ):
            ImageCutter(test_image_path, -1, output_dir)

    def test_init_non_perfect_square_pieces(self, test_image_path, output_dir):
        """Test ImageCutter initialization with non-perfect square number of pieces."""
        with pytest.raises(InvalidPiecesError, match="must be a perfect square"):
            ImageCutter(test_image_path, 5, output_dir)

        with pytest.raises(InvalidPiecesError, match="must be a perfect square"):
            ImageCutter(test_image_path, 10, output_dir)

    def test_init_creates_output_directory(self, test_image_path, temp_dir):
        """Test that ImageCutter creates output directory if it doesn't exist."""
        output_dir = os.path.join(temp_dir, "new_output")
        assert not os.path.exists(output_dir)

        cutter = ImageCutter(test_image_path, 4, output_dir)
        # The base output directory should be created
        assert os.path.exists(output_dir)
        # The subdirectory with timestamp should also be created
        assert os.path.exists(cutter.output_directory)

    def test_cut_image_basic(self, test_image_path, output_dir):
        """Test basic image cutting functionality."""
        cutter = ImageCutter(test_image_path, 4, output_dir)
        filenames = cutter.cut_image()

        # Check that correct number of pieces were created
        assert len(filenames) == 4

        # Check that all files exist (in the actual output directory)
        for filename in filenames:
            file_path = os.path.join(cutter.output_directory, filename)
            assert os.path.exists(file_path)

        # Check that all filenames are unique
        assert len(set(filenames)) == len(filenames)

        # Check that filenames follow the expected pattern
        for filename in filenames:
            assert filename.startswith("piece_")
            assert filename.endswith(".png")

    def test_cut_image_9_pieces(self, test_image_path, output_dir):
        """Test cutting image into 9 pieces (3x3 grid)."""
        cutter = ImageCutter(test_image_path, 9, output_dir)
        filenames = cutter.cut_image()

        assert len(filenames) == 9
        assert cutter.grid_size == 3

        # Verify all pieces exist and have correct dimensions
        piece_width, piece_height = cutter.get_piece_dimensions()

        for filename in filenames:
            piece_path = os.path.join(cutter.output_directory, filename)
            with Image.open(piece_path) as piece_img:
                assert piece_img.size == (piece_width, piece_height)

    def test_cut_image_16_pieces(self, test_image_path, output_dir):
        """Test cutting image into 16 pieces (4x4 grid)."""
        cutter = ImageCutter(test_image_path, 16, output_dir)
        filenames = cutter.cut_image()

        assert len(filenames) == 16
        assert cutter.grid_size == 4

    def test_get_piece_dimensions(self, test_image_path, output_dir):
        """Test getting piece dimensions."""
        cutter = ImageCutter(test_image_path, 4, output_dir)
        width, height = cutter.get_piece_dimensions()

        # For a 400x400 image cut into 4 pieces (2x2), each piece should be 200x200
        assert width == 200
        assert height == 200

    def test_get_grid_size(self, test_image_path, output_dir):
        """Test getting grid size."""
        cutter = ImageCutter(test_image_path, 9, output_dir)
        assert cutter.get_grid_size() == 3

        cutter = ImageCutter(test_image_path, 16, output_dir)
        assert cutter.get_grid_size() == 4

    def test_random_filenames_are_unique(self, test_image_path, output_dir):
        """Test that multiple runs produce unique filenames."""
        cutter = ImageCutter(test_image_path, 4, output_dir)

        # Run cutting multiple times
        all_filenames = []
        for _ in range(3):
            filenames = cutter.cut_image()
            all_filenames.extend(filenames)

        # All filenames should be unique (ensured by the unique filename generation)
        assert len(set(all_filenames)) == len(all_filenames)

    def test_pieces_have_correct_format(self, test_image_path, output_dir):
        """Test that saved pieces have correct image format."""
        cutter = ImageCutter(test_image_path, 4, output_dir)
        filenames = cutter.cut_image()

        for filename in filenames:
            piece_path = os.path.join(cutter.output_directory, filename)
            with Image.open(piece_path) as piece_img:
                assert piece_img.format == "PNG"
                assert piece_img.mode == "RGB"

    def test_different_image_sizes(self, temp_dir, output_dir):
        """Test cutting images of different sizes."""
        # Test with a non-square image
        image_path = os.path.join(temp_dir, "rect_image.png")
        ImageCutter.create_test_image(600, 300, image_path)

        cutter = ImageCutter(image_path, 4, output_dir)
        filenames = cutter.cut_image()

        assert len(filenames) == 4

        # Check piece dimensions
        width, height = cutter.get_piece_dimensions()
        assert width == 300  # 600 / 2
        assert height == 150  # 300 / 2

    def test_create_test_image(self, temp_dir):
        """Test the create_test_image static method."""
        image_path = os.path.join(temp_dir, "created_test.png")
        result_path = ImageCutter.create_test_image(200, 200, image_path)

        assert result_path == image_path
        assert os.path.exists(image_path)

        with Image.open(image_path) as img:
            assert img.size == (200, 200)
            assert img.mode == "RGB"

    def test_cut_image_with_different_formats(self, temp_dir, output_dir):
        """Test cutting images with different input formats."""
        # Create a JPEG test image
        jpeg_path = os.path.join(temp_dir, "test.jpg")
        img = Image.new("RGB", (400, 400), color="red")
        img.save(jpeg_path, "JPEG")

        cutter = ImageCutter(jpeg_path, 4, output_dir)
        filenames = cutter.cut_image()

        assert len(filenames) == 4

        # Verify output pieces are still PNG
        for filename in filenames:
            piece_path = os.path.join(cutter.output_directory, filename)
            with Image.open(piece_path) as piece_img:
                assert piece_img.format == "PNG"

    def test_large_number_of_pieces(self, test_image_path, output_dir):
        """Test cutting image into a large number of pieces."""
        cutter = ImageCutter(test_image_path, 64, output_dir)  # 8x8 grid
        filenames = cutter.cut_image()

        assert len(filenames) == 64
        assert cutter.grid_size == 8

        # Check that piece dimensions are reasonable
        width, height = cutter.get_piece_dimensions()
        assert width == 50  # 400 / 8
        assert height == 50  # 400 / 8

    def test_custom_exceptions_attributes(self, test_image_path, output_dir):
        """Test that custom exceptions have the correct attributes."""
        # Test InvalidPiecesError with negative number
        try:
            ImageCutter(test_image_path, -5, output_dir)
        except InvalidPiecesError as e:
            assert e.num_pieces == -5
            assert "must be positive" in str(e)

        # Test InvalidPiecesError with non-perfect square
        try:
            ImageCutter(test_image_path, 7, output_dir)
        except InvalidPiecesError as e:
            assert e.num_pieces == 7
            assert "must be a perfect square" in str(e)

        # Test ImageNotFoundError
        try:
            ImageCutter("missing_file.png", 4, output_dir)
        except ImageNotFoundError as e:
            assert e.image_path == "missing_file.png"
            assert "Input image not found" in str(e)

    def test_exception_inheritance(self):
        """Test that custom exceptions inherit from the correct base classes."""
        from src.image_processing.exceptions import ImageProcessingError

        # Test InvalidPiecesError inheritance
        exc = InvalidPiecesError(5)
        assert isinstance(exc, ImageProcessingError)
        assert isinstance(exc, Exception)

        # Test ImageNotFoundError inheritance
        exc = ImageNotFoundError("test.png")
        assert isinstance(exc, ImageProcessingError)
        assert isinstance(exc, Exception)
