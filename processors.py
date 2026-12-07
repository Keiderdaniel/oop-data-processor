from abc import ABC, abstractmethod
import csv
import pandas as pd
import json
import logging
from decimal import Decimal, InvalidOperation
from pathlib import Path

class BaseProcessor(ABC):
    """
    Abstract base class for data processors.
    """
    def __init__ (self, input_file: str, output_file: str):
        """
        Initializes the processor.
        """
        self.input_file = Path(input_file)
        self.output_file = Path(output_file)
        
        if self.input_file.resolve() == self.output_file.resolve():
            raise ValueError("Input and output files cannot be the same")
        
        self.data = []
        self.processed_data = {}
        
    def _ensure_output_dir(self) -> None:
        """Ensures the output directory exists before saving"""
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

    @abstractmethod 
    def read_data(self):
        """
        Reads data from the input file.
        """
        pass

    @abstractmethod
    def process_data(self):
        """
        Processes the data from the input file.
        """
        pass
    
    @abstractmethod
    def save_data(self):
        """
        Saves the processed data to the output file.
        """
        pass

class TxtProcessor(BaseProcessor):
    """
    Processor for TXT files.
    """
    def read_data(self) -> None:
        """
        Reads data from the TXT file and stores it in self.data.
        
        Raises:
            FileNotFoundError: If the input file does not exist.
        """
        try:
            self.data=[]
            with open(self.input_file, "r", encoding="utf-8") as f:
                for l in f:
                    self.data.append(l)
        except FileNotFoundError:
            raise FileNotFoundError(f'The input file was not found: {self.input_file}')
                
    def process_data(self) -> None:
        """
        Processes the TXT data by removing whitespaces and empty lines.
        """
        clean_data = []
        for l in self.data:
            clean_line = l.strip().upper()
            if clean_line:
                clean_data.append(clean_line)
        self.data = clean_data
            

    def save_data(self) -> None:
        """
        Saves the processed data to the output TXT file.
        """
        self._ensure_output_dir()
        
        try:
            with open(self.output_file, "w", encoding="utf8") as f:
                for item in self.data:
                    f.write(item + "\n")
        except PermissionError:
            raise 

class CsvProcessor(BaseProcessor):
    """
    Processor for CSV files.
    """
    def read_data(self) -> None:
        """
        Reads data from the input file and stores it in self.data.
        
        Raises:
            FileNotFound: If the file does not exist.
        """
        try:
            self.data=[]
            with open(self.input_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                if (not reader.fieldnames or "category" not in reader.fieldnames 
                or "value" not in reader.fieldnames):
                    raise ValueError(
                        "CSV file is missing required columns."
                        "Please ensure the file has 'category' and 'value' headers")
                for l in reader:
                    self.data.append(l)
        except FileNotFoundError:
            raise FileNotFoundError(f'The input file was not found: {self.input_file}')
            
        
    def process_data(self) -> None:
        """
        Processes the CSV data by grouping items by categories
        and calculating the total value of each category.
        Invalid values are skipped.
        
        Raises:
            ValueError: If the value of an item is invalid.
        """
        totals = {}
        for item in self.data:
            try:
                category = item["category"]
                value = Decimal(item["value"])
                if category in totals:
                    totals[category] = totals[category] + value
                else:
                    totals[category] = value
            except KeyError as e:
                logging.warning(f'Missing required column in CSV: {e}')
                raise KeyError(f'Missing required column: {e}')
            except InvalidOperation:
                logging.warning(f'Invalid value found for item {item}')
                raise InvalidOperation(f'Invalid value found {item}')
        self.processed_data = totals
        
    def save_data(self) -> None:
        """
        Saves the processed data to the output CSV file.
        """
        self._ensure_output_dir()
        
        try:
            with open(self.output_file, "w", encoding="utf8", newline="") as f:    
                writer = csv.writer(f)
                writer.writerow(["category", "total_value"])
                for category, value in self.processed_data.items():
                    writer.writerow([category.title(), f"{value:.2f}"])
        except PermissionError:
                raise PermissionError(f'Permision Denied creating the output file: {self.output_file}.')

class ExcelProcessor(BaseProcessor):
    """
    Processor for Excel files.
    """
    def read_data(self) -> None:
        """
        Reads data from the input EXCEL file and stores it in self.data
        """
        try:
            self.data = pd.read_excel(self.input_file)
        except FileNotFoundError:
            raise FileNotFoundError(f'The input file was not found: {self.input_file}')
        except ValueError as e:
            raise ValueError(f'The file is not a valid xlsx file: {self.input_file}')
 
    def process_data(self) -> None:
        """
        Processes The EXCEL data by grouping by "category" and summing "value"
        """
        if "category" not in self.data.columns or "value" not in self.data.columns:
            raise KeyError('The Excel file must contain "category" and "value" columns')
        self.processed_data = self.data.groupby("category")["value"].sum().reset_index()
            
    def save_data(self) -> None:
        """
        Saves the processed data to the output EXCEL file.
        """
        self._ensure_output_dir()
        try:
            self.processed_data.to_excel(self.output_file, index=False)
        except PermissionError:
            raise PermissionError(f'Permission denied when saving to {self.output_file}')
        
class JsonProcessor(BaseProcessor):
    """
    Processor for JSON files.
    """
    def read_data(self) -> None:
        """
        Reads data form the input JSON file and stores it in self.data
        
        Raises: 
            FileNotFoundError: if the input file does not exist.
            json.JSONDecodeError: if the file content is not valid JSON.
        """
        try:
            self.data=[]
            with open(self.input_file, "r", encoding="utf8") as f:
                self.data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f'The file was not found: {self.input_file}')
        except json.JSONDecodeError:
            raise ValueError(f'Invalid JSON format in file: {self.input_file}')
            
    def process_data(self) -> None:
        """
        Processes the JSON data by validating the structure, filtering invalid 
        records, and aggregating the total value per category.
        """
    
        if not isinstance(self.data, list):
            raise ValueError('Invalid JSON structure: Must be a list.')
        totals = {}
        for item in self.data:
            if (not isinstance(item, dict)
                or "id" not in item 
                or "category" not in item 
                or "value" not in item):
                logging.warning(f'Invalid JSON record {item}')
                raise ValueError(f'Invalid JSON record {item}')
        
            category=item['category']
            value=Decimal(item['value'])
            
            if category in totals:
                totals[category] += value
            else:
                totals[category] = value
                
        self.processed_data = [
            {'category': cat, 'total_value': str(val)}
            for cat, val in totals.items()
        ]
            
    def save_data(self) -> None:
        """
        Saves the processed data to the output JSON file.
        """
        self._ensure_output_dir()

        try:
            with open(self.output_file, "w", encoding="utf-8") as f:
                json.dump(self.processed_data, f, indent=4)
        except PermissionError:
            raise PermissionError(f'Permission denied when saving to {self.output_file}')