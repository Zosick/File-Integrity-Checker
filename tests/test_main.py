import sys
import os
import tempfile
from unittest.mock import patch, call
import pytest
from src import main, hash_utils

@pytest.fixture
def temp_file():
    """Create a temporary file with known content."""
    content = b"test file content"
    # Create a temporary file
    fd, file_path = tempfile.mkstemp()
    with os.fdopen(fd, 'wb') as f:
        f.write(content)
    yield file_path, content
    os.unlink(file_path)


@pytest.fixture
def mock_main_functions():
    """Mock functions in main that interact with the console."""
    with patch('src.main.clear_console') as mock_clear, \
         patch('src.main.print_header') as mock_header, \
         patch('builtins.input', return_value='y') as mock_input, \
         patch('builtins.print') as mock_print:
        yield mock_clear, mock_header, mock_input, mock_print

# --- Tests for process_verification ---

def test_process_verification_match(capsys, temp_file):
    """Test the verification process with a matching hash."""
    file_path, _ = temp_file
    # MD5 hash for "test file content"
    hashes = ["c785060c866796cc2a1708c997154c8e"]

    main.process_verification(file_path, hashes)

    captured = capsys.readouterr()
    assert "✅ VERIFIED" in captured.out
    assert "This file is official and undamaged." in captured.out

def test_process_verification_no_match(capsys, temp_file):
    """Test the verification process with a non-matching hash."""
    file_path, _ = temp_file
    hashes = ["thisisafakehash12345678901234567890"]

    # We need to mock detect_algorithm to handle the fake hash
    with patch('src.hash_utils.detect_algorithm', return_value=([], 'thisisafakehash12345678901234567890')):
        main.process_verification(file_path, hashes)

    captured = capsys.readouterr()
    assert "❌ NO MATCH" in captured.out
    assert "This file may be corrupted" in captured.out

# --- Tests for CLI mode ---

def test_run_cli_success(mock_main_functions, temp_file):
    """Test the CLI with a valid file and hash."""
    file_path, _ = temp_file
    md5_hash = "c785060c866796cc2a1708c997154c8e"

    with patch.object(sys, 'argv', ['main.py', file_path, md5_hash]):
        with patch('src.main.process_verification') as mock_process:
            main.run_cli()
            mock_process.assert_called_once_with(file_path, [md5_hash])

def test_run_cli_file_not_found(mock_main_functions):
    """Test the CLI with a non-existent file."""
    with patch.object(sys, 'argv', ['main.py', 'nonexistent.txt', 'somehash']):
        with pytest.raises(SystemExit) as e:
            main.run_cli()
        assert e.value.code == 1
    # Check that an error message was printed
    assert any("File not found" in call.args[0] for call in mock_main_functions[3].call_args_list)


def test_run_cli_no_hash(mock_main_functions, temp_file):
    """Test the CLI with a file but no hash."""
    file_path, _ = temp_file
    with patch.object(sys, 'argv', ['main.py', file_path]):
        with pytest.raises(SystemExit) as e:
            main.run_cli()
        assert e.value.code == 1
    # Check that an error message was printed
    assert any("No hash provided" in call.args[0] for call in mock_main_functions[3].call_args_list)
