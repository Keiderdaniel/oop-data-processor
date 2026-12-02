
from processors import TxtProcessor, CsvProcessor, ExcelProcessor, JsonProcessor
import sys
from pathlib import Path
import argparse
import logging

def configure_terminal_logging()->None:
    stream_handler=logging.StreamHandler(sys.stderr)
    stream_handler.setLevel(logging.WARNING)
    
    Path('logs').mkdir(exist_ok=True)
    
    file_handler=logging.FileHandler('logs/application.log')
    file_handler.setLevel(logging.DEBUG)
    
    logging.basicConfig(
    handlers=[stream_handler, file_handler],
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
    )

    
def main()->None:
    
    configure_terminal_logging()
    
    parser = argparse.ArgumentParser(description="File Processor CLI")
    
    parser.add_argument(
        "--type",
        choices=["txt", "csv", "excel", "json"],
        required=True,
        help="Type of file to process"
    )
    parser.add_argument("--input", required=True, help="Path to the input file")
    parser.add_argument("--output", required=True, help='Path to the output file')
    
    args = parser.parse_args()
    
    processors = {
        "txt": TxtProcessor,
        "csv": CsvProcessor,
        "excel": ExcelProcessor,
        "json": JsonProcessor
    }
    
    processor_class = processors[args.type]
    
    try:
        processor = processor_class(input_file=args.input, output_file=args.output)
        processor.read_data()
        processor.process_data()
        processor.save_data()
        logging.info(f'{args.type.upper()} processing complete')
        print(f'Successfully processed! {args.input} -> {args.output}')
        return 0
    
    except Exception as e:
        logging.error(f'Failed to process {args.type.upper()} file: {e}')
        print(f'Error: {e}')
        return 1

if __name__ == "__main__": 
    sys.exit(main())