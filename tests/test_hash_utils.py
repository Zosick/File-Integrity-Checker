
import os
import tempfile
from unittest.mock import patch, mock_open
import pytest
from src import hash_utils

# --- Test Data ---

@pytest.fixture
def temp_file():
    """Create a temporary file with known content."""
    content = b"test file content"
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(content)
        file_path = f.name
    yield file_path, content
    os.unlink(file_path)

# --- Tests for detect_algorithm ---

def test_detect_algorithm_with_known_length():
    """Test detecting algorithm from a simple hash string of known length."""
    alg, val = hash_utils.detect_algorithm("d41d8cd98f00b204e9800998ecf8427e")
    assert alg == ["MD5"]
    assert val == "d41d8cd98f00b204e9800998ecf8427e"

def test_detect_algorithm_with_colon_prefix():
    """Test detecting algorithm with an explicit algorithm name prefix."""
    alg, val = hash_utils.detect_algorithm("SHA256:d41d8cd98f00b204e9800998ecf8427e")
    assert alg == ["SHA256"]
    assert val == "d41d8cd98f00b204e9800998ecf8427e"

def test_detect_algorithm_unknown_length():
    """Test that an empty list is returned for unknown hash lengths."""
    alg, val = hash_utils.detect_algorithm("abc12345")
    assert alg == []
    assert val == "abc12345"

# --- Tests for validate_file_path ---

def test_validate_file_path_success(temp_file):
    """Test that a valid, readable file path is returned."""
    file_path, _ = temp_file
    path, error = hash_utils.validate_file_path(file_path)
    assert path == file_path
    assert error is None

def test_validate_file_path_not_found():
    """Test that an error is returned for a non-existent file."""
    path, error = hash_utils.validate_file_path("non_existent_file.txt")
    assert path is None
    assert "File not found" in error

@patch("os.access", return_value=False)
def test_validate_file_path_not_readable(mock_access, temp_file):
    """Test that an error is returned for a file without read permissions."""
    file_path, _ = temp_file
    # We need to patch os.path.isfile to return True for this path
    with patch("os.path.isfile", return_value=True):
        path, error = hash_utils.validate_file_path(file_path)
        assert path is None
        assert "File not found or unreadable" in error


# --- Tests for parse_hash_input ---

def test_parse_hash_input_raw_string():
    """Test parsing a single raw hash string."""
    hashes, error = hash_utils.parse_hash_input("d41d8cd98f00b204e9800998ecf8427e")
    assert hashes == ["d41d8cd98f00b204e9800998ecf8427e"]
    assert error is None

def test_parse_hash_input_from_file():
    """Test parsing hashes from a file."""
    file_content = "d41d8cd98f00b204e9800998ecf8427e\nSHA1:a94a8fe5ccb19ba61c4c0873d391e987982fbbd3"
    m = mock_open(read_data=file_content)
    with patch("builtins.open", m):
        with patch("os.path.isfile", return_value=True):
            hashes, error = hash_utils.parse_hash_input("dummy_path.txt")
            assert sorted(hashes) == sorted([
                "d41d8cd98f00b204e9800998ecf8427e",
                "SHA1:a94a8fe5ccb19ba61c4c0873d391e987982fbbd3"
            ])
            assert error is None

def test_parse_hash_input_no_hashes_found():
    """Test that an error is returned when no valid hashes are found."""
    hashes, error = hash_utils.parse_hash_input("this is not a hash")
    assert hashes is None
    assert "That doesn't look like a valid hash" in error

# --- Tests for compute_hashes ---

def test_compute_hashes_success(temp_file):
    """Test computing MD5 and SHA1 hashes for a file."""
    file_path, _ = temp_file
    hashes = hash_utils.compute_hashes(file_path, ["md5", "sha1"])
    assert hashes["MD5"] == "9531343a313395646923b93286752428"
    assert hashes["SHA1"] == "3a125237422a37997b8373868da2c7c79ae4749d"

def test_compute_hashes_file_not_found():
    """Test that an empty dict is returned if the file doesn't exist."""
    hashes = hash_utils.compute_hashes("non_existent_file.txt", ["md5"])
    assert hashes == {}
