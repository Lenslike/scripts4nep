"""Tests for file I/O utilities."""

import pytest
from pathlib import Path
import tempfile
import shutil

from scripts4nep.utils.file_io import (
    ensure_file_exists,
    ensure_dir_exists,
    safe_read_file,
    safe_write_file,
    get_files_by_pattern,
    backup_file,
)


class TestFileIO:
    """Test suite for file I/O utilities."""

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for tests."""
        temp_path = Path(tempfile.mkdtemp())
        yield temp_path
        # Cleanup
        if temp_path.exists():
            shutil.rmtree(temp_path)

    def test_ensure_file_exists_success(self, temp_dir):
        """Test ensure_file_exists with existing file."""
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")

        result = ensure_file_exists(test_file)
        assert result == test_file
        assert result.exists()

    def test_ensure_file_exists_missing(self, temp_dir):
        """Test ensure_file_exists with missing file."""
        test_file = temp_dir / "missing.txt"

        with pytest.raises(FileNotFoundError) as exc_info:
            ensure_file_exists(test_file)

        assert "not found" in str(exc_info.value).lower()

    def test_ensure_dir_exists_create(self, temp_dir):
        """Test ensure_dir_exists with create=True."""
        test_dir = temp_dir / "new_dir"
        assert not test_dir.exists()

        result = ensure_dir_exists(test_dir, create=True)
        assert result == test_dir
        assert result.exists()
        assert result.is_dir()

    def test_ensure_dir_exists_no_create(self, temp_dir):
        """Test ensure_dir_exists with create=False."""
        test_dir = temp_dir / "missing_dir"

        with pytest.raises(FileNotFoundError):
            ensure_dir_exists(test_dir, create=False)

    def test_safe_read_file(self, temp_dir):
        """Test safe_read_file."""
        test_file = temp_dir / "test.txt"
        content = ["line 1\n", "line 2\n", "line 3\n"]
        test_file.write_text("".join(content))

        result = safe_read_file(test_file)
        assert result == content

    def test_safe_write_file(self, temp_dir):
        """Test safe_write_file."""
        test_file = temp_dir / "output.txt"
        content = ["line 1\n", "line 2\n"]

        result = safe_write_file(test_file, content)
        assert result == test_file
        assert test_file.exists()
        assert test_file.read_text() == "".join(content)

    def test_safe_write_file_string(self, temp_dir):
        """Test safe_write_file with string content."""
        test_file = temp_dir / "output.txt"
        content = "single line content"

        safe_write_file(test_file, content)
        assert test_file.read_text() == content

    def test_get_files_by_pattern(self, temp_dir):
        """Test get_files_by_pattern."""
        # Create test files
        (temp_dir / "test1.xyz").write_text("test")
        (temp_dir / "test2.xyz").write_text("test")
        (temp_dir / "test.out").write_text("test")

        # Test pattern matching
        xyz_files = get_files_by_pattern(temp_dir, "*.xyz")
        assert len(xyz_files) == 2
        assert all(f.suffix == ".xyz" for f in xyz_files)

        out_files = get_files_by_pattern(temp_dir, "*.out")
        assert len(out_files) == 1

    def test_get_files_by_pattern_recursive(self, temp_dir):
        """Test get_files_by_pattern with recursive search."""
        # Create nested structure
        subdir = temp_dir / "subdir"
        subdir.mkdir()
        (temp_dir / "test1.xyz").write_text("test")
        (subdir / "test2.xyz").write_text("test")

        # Non-recursive
        files = get_files_by_pattern(temp_dir, "*.xyz", recursive=False)
        assert len(files) == 1

        # Recursive
        files = get_files_by_pattern(temp_dir, "*.xyz", recursive=True)
        assert len(files) == 2

    def test_backup_file(self, temp_dir):
        """Test backup_file."""
        test_file = temp_dir / "important.txt"
        test_file.write_text("important content")

        backup_path = backup_file(test_file)
        assert backup_path is not None
        assert backup_path.exists()
        assert backup_path.name == "important.txt.bak"
        assert backup_path.read_text() == "important content"

    def test_backup_file_multiple(self, temp_dir):
        """Test backup_file with multiple backups."""
        test_file = temp_dir / "important.txt"
        test_file.write_text("content")

        # First backup
        backup1 = backup_file(test_file)
        assert backup1.name == "important.txt.bak"

        # Second backup (should create .bak.1)
        backup2 = backup_file(test_file)
        assert backup2.name == "important.txt.bak.1"

        assert backup1.exists()
        assert backup2.exists()

    def test_backup_file_missing(self, temp_dir):
        """Test backup_file with non-existent file."""
        test_file = temp_dir / "missing.txt"

        result = backup_file(test_file)
        assert result is None
