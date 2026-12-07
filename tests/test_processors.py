import sys
import pytest
import json
import pandas as pd
from decimal import Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from processors import TxtProcessor, CsvProcessor, JsonProcessor, ExcelProcessor

def test_txt_processor_cleans_data(tmp_path: Path) -> None:
    """Test that TXT processor strips whitespaces, removes empty lines and 
    converts to uppercase."""
    
    output_file = tmp_path / "output.txt"
    
    processor = TxtProcessor(
        input_file = "tests/fixtures/sample.txt",
        output_file = str(output_file)
    )
    
    processor.read_data()
    processor.process_data()
    processor.save_data()
    
    with open(output_file, 'r', encoding='utf-8') as f:
        saved_lines = f.readlines()
        
    clean_lines = [line.strip() for line in saved_lines]
    
    assert clean_lines == ['HELLO WORLD', 'PYTHON IS GREAT']
    
    
@pytest.mark.parametrize('processor_class, file_type', [
    (TxtProcessor, 'txt'),
    (CsvProcessor, 'csv'),
    (ExcelProcessor, 'xlsx'),
    (JsonProcessor, 'json'),
])
def test_processor_missing_file(processor_class, file_type) -> None:
    """Test that all processors raise FileNotFoundError when the input file
    does not exist."""
    processor = processor_class(f'non_existent.{file_type}', f'output.{file_type}')
    with pytest.raises(FileNotFoundError):
        processor.read_data()
    
def test_input_equals_output_raises_error() -> None:
    """Test that BaseProcessors raises ValueError if input and output paths
    are identical."""
    
    with pytest.raises(ValueError, match="Input and output files cannot be the same"):
        TxtProcessor('same.txt', 'same.txt')
        
@pytest.mark.parametrize('processor_class, file_type', [
    (TxtProcessor, 'txt'),
    (CsvProcessor, 'csv'),
    (JsonProcessor, 'json'),
])

def test_repeated_reads(processor_class, file_type)->None:
    processor=processor_class(
        input_file=f'tests/fixtures/sample.{file_type}',
        output_file=f'output.{file_type}'
        )
    
    processor.read_data()
    first_count=len(processor.data)
    processor.read_data()
    second_count=len(processor.data)
    
    assert first_count==second_count
        
def test_csv_processor_cleans_data(tmp_path: Path) -> None:
    """Test that CSV processor correctly groups categories and calculates
    totals"""
    
    output_file = tmp_path / "output.csv"
    processor = CsvProcessor(
        input_file = "tests/fixtures/sample.csv",
        output_file = str(output_file)
    )
    
    processor.read_data()
    processor.process_data()
    processor.save_data()
    
    with open(output_file, 'r', encoding='utf-8') as f:
        saved_lines = f.readlines()
        
    clean_lines = [line.strip() for line in saved_lines]
    assert clean_lines == [
        'category,total_value',
        'Electronics,150.50',
        'Books,20.00'
        ]

def test_json_processor_cleans_data(tmp_path: Path) -> None:
    """Test that JSON processor filters invalid items and extract specific 
    keys"""
    
    output_file = tmp_path / "output.json"
    
    processor = JsonProcessor(
        input_file = "tests/fixtures/sample.json",
        output_file = str(output_file)
    )
    
    processor.read_data()
    processor.process_data()
    processor.save_data()
    
    with open(output_file, 'r', encoding='utf-8') as f:
        saved_data = json.load(f)
        
        assert saved_data == [
            {'category': "electronics", "total_value": '180'},
            {'category': 'books', 'total_value': '30'}
        ]
        
def test_excel_processor_cleans_data(tmp_path: Path) -> None:
    """Test that Excel processor groups by category and sums the values"""
    output_file = tmp_path / "output.xlsx"
    
    processor = ExcelProcessor(
        input_file="tests/fixtures/sample.xlsx",
        output_file=str(output_file)
    )
    
    processor.read_data()
    processor.process_data()
    processor.save_data()
    
    output_df = pd.read_excel(output_file)
    
    assert output_df['category'].tolist()  == ['books', 'clothing', 'electronics']
    assert output_df['value'].tolist() == [50, 120, 2050]
