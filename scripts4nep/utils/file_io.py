"""File I/O utilities with robust error handling."""

import os
from pathlib import Path
from typing import List, Optional, Union
import logging

logger = logging.getLogger(__name__)


def ensure_file_exists(file_path: Union[str, Path], file_description: str = "File") -> Path:
    """
    Check if a file exists and return Path object.

    Args:
        file_path: Path to the file
        file_description: Description for error message

    Returns:
        Path object if file exists

    Raises:
        FileNotFoundError: If file doesn't exist with friendly message

    Example:
        >>> input_file = ensure_file_exists("data.xyz", "Input XYZ file")
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(
            f"{file_description} not found: {path.absolute()}\n"
            f"Please check the file path and try again."
        )
    if not path.is_file():
        raise ValueError(f"{file_description} is not a file: {path.absolute()}")
    return path


def ensure_dir_exists(dir_path: Union[str, Path], create: bool = True) -> Path:
    """
    Check if a directory exists, optionally create it.

    Args:
        dir_path: Path to the directory
        create: Whether to create the directory if it doesn't exist

    Returns:
        Path object

    Example:
        >>> output_dir = ensure_dir_exists("output", create=True)
    """
    path = Path(dir_path)
    if not path.exists():
        if create:
            path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {path}")
        else:
            raise FileNotFoundError(f"Directory not found: {path.absolute()}")
    elif not path.is_dir():
        raise ValueError(f"Path exists but is not a directory: {path.absolute()}")
    return path


def safe_read_file(file_path: Union[str, Path], encoding: str = 'utf-8') -> List[str]:
    """
    Safely read a file with error handling.

    Args:
        file_path: Path to the file
        encoding: File encoding (default: utf-8)

    Returns:
        List of lines from the file

    Raises:
        FileNotFoundError: If file doesn't exist
        UnicodeDecodeError: If encoding is incorrect

    Example:
        >>> lines = safe_read_file("input.txt")
    """
    path = ensure_file_exists(file_path)
    try:
        with open(path, 'r', encoding=encoding) as f:
            return f.readlines()
    except UnicodeDecodeError as e:
        logger.error(f"Encoding error reading {path}: {e}")
        raise


def safe_write_file(
    file_path: Union[str, Path],
    content: Union[str, List[str]],
    mode: str = 'w',
    encoding: str = 'utf-8'
) -> Path:
    """
    Safely write content to a file.

    Args:
        file_path: Path to the output file
        content: String or list of strings to write
        mode: Write mode ('w' for overwrite, 'a' for append)
        encoding: File encoding (default: utf-8)

    Returns:
        Path object of the written file

    Example:
        >>> safe_write_file("output.txt", ["line1\\n", "line2\\n"])
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(path, mode, encoding=encoding) as f:
            if isinstance(content, list):
                f.writelines(content)
            else:
                f.write(content)
        logger.info(f"Successfully wrote to: {path}")
        return path
    except IOError as e:
        logger.error(f"Error writing to {path}: {e}")
        raise


def get_files_by_pattern(
    directory: Union[str, Path],
    pattern: str = "*",
    recursive: bool = False
) -> List[Path]:
    """
    Get list of files matching a pattern.

    Args:
        directory: Directory to search in
        pattern: Glob pattern (e.g., "*.xyz", "POSCAR*")
        recursive: Whether to search recursively

    Returns:
        List of Path objects matching the pattern

    Example:
        >>> xyz_files = get_files_by_pattern(".", "*.xyz")
    """
    dir_path = ensure_dir_exists(directory, create=False)

    if recursive:
        files = list(dir_path.rglob(pattern))
    else:
        files = list(dir_path.glob(pattern))

    # Filter to only files (not directories)
    files = [f for f in files if f.is_file()]

    logger.debug(f"Found {len(files)} files matching '{pattern}' in {dir_path}")
    return files


def backup_file(file_path: Union[str, Path], suffix: str = ".bak") -> Optional[Path]:
    """
    Create a backup of a file before modifying it.

    Args:
        file_path: Path to the file to backup
        suffix: Suffix for backup file (default: .bak)

    Returns:
        Path to backup file, or None if original doesn't exist

    Example:
        >>> backup_file("important.txt")
        PosixPath('important.txt.bak')
    """
    path = Path(file_path)
    if not path.exists():
        logger.warning(f"Cannot backup non-existent file: {path}")
        return None

    backup_path = path.with_suffix(path.suffix + suffix)

    # If backup already exists, add number
    counter = 1
    while backup_path.exists():
        backup_path = path.with_suffix(f"{path.suffix}{suffix}.{counter}")
        counter += 1

    import shutil
    shutil.copy2(path, backup_path)
    logger.info(f"Created backup: {backup_path}")
    return backup_path
