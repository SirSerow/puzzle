"""
Custom exceptions for the image processing module.
"""

from typing import Optional


class ImageProcessingError(Exception):
    """Base exception for image processing errors."""

    pass


class InvalidPiecesError(ImageProcessingError):
    """
    Exception raised when the number of pieces is invalid.

    This exception is raised when:
    - The number of pieces is not positive
    - The number of pieces is not a perfect square
    """

    def __init__(self, num_pieces: int, message: Optional[str] = None):
        self.num_pieces = num_pieces
        if message is None:
            if num_pieces <= 0:
                message = f"Number of pieces ({num_pieces}) must be positive"
            else:
                message = f"Number of pieces ({num_pieces}) must be a perfect square"

        super().__init__(message)


class ImageNotFoundError(ImageProcessingError):
    """Exception raised when the input image file is not found."""

    def __init__(self, image_path: str):
        self.image_path = image_path
        message = f"Input image not found: {image_path}"
        super().__init__(message)


class InvalidImageFormatError(ImageProcessingError):
    """Exception raised when the image format is not supported."""

    def __init__(self, image_path: str, format_info: Optional[str] = None):
        self.image_path = image_path
        self.format_info = format_info
        message = f"Invalid or unsupported image format for: {image_path}"
        if format_info:
            message += f" ({format_info})"
        super().__init__(message)
