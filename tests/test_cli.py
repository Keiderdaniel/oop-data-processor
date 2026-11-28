import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import main

def test_cli_success_exit_code(monkeypatch, tmp_path) -> None:
    """Test that the CLI returns exit code 0 on success."""
    output_file = tmp_path / "out.txt"
    monkeypatch.setattr('sys.argv', [
     'main.py', '--type', 'txt',
     '--input', 'tests/fixtures/sample.txt',
     '--output', str(output_file)   
    ])
    
    exit_code = main()
    assert exit_code == 0
    
def test_cli_failure_exit_code(monkeypatch, tmp_path) -> None:
    """Test that the CLI returns exit code 1 when the file is missing"""
    output_file = tmp_path / "out.txt"
    monkeypatch.setattr('sys.argv', [
        'main.py', '--type', 'txt', 
        '--input', 'does_not_exist.txt',
        '--output', str(output_file)
    ])
    
    exit_code = main()
    assert exit_code == 1