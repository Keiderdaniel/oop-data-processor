import sys
import subprocess
from pathlib import Path

def test_cli_success_exit_code(tmp_path: Path) -> None:
    """Test that the CLI returns exit code 0 on success."""
    output_file = tmp_path / "out.txt"
    command=[sys.executable,
     'main.py', '--type', 'txt',
     '--input', 'tests/fixtures/sample.txt',
     '--output', str(output_file)   
    ]
    
    result=subprocess.run(command, capture_output=True, text=True)
    assert result.returncode==0
    assert output_file.exists()
    
def test_cli_failure_exit_code(tmp_path: Path) -> None:
    """Test that the CLI returns exit code 1 when the file is missing"""
    output_file = tmp_path / "out.txt"
    command=[sys.executable,
        'main.py', '--type', 'txt', 
        '--input', 'does_not_exist.txt',
        '--output', str(output_file)
    ]
    
    result=subprocess.run(command, capture_output=True, text=True)
    assert result.returncode==1
    assert not output_file.exists()
    
    