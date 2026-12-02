
from processors import TxtProcessor, CsvProcessor, ExcelProcessor, JsonProcessor
import sys
from pathlib import Path
import argparse
import logging

def configure_terminal_logging()->None:
    if logging.getLogger().hasHandlers():
        return
    stream_handler=logging.StreamHandler(sys.stderr)
    stream_handler.setLevel(logging.WARNING)

    handlers= [stream_handler]
    
    PROJECT_DIR=Path(__file__).resolve().parent
    LOG_DIR=PROJECT_DIR/"logs/"
    LOG_FILE=LOG_DIR/'application.log'

    error_message=None
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
    
        file_handler=logging.FileHandler(LOG_FILE)
        file_handler.setLevel(logging.DEBUG)
        handlers.append(file_handler)
        
    except OSError as e:
        error_message=str(e)
    
    logging.basicConfig(
        handlers=handlers,
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
        )

    if error_message is not None:
        logging.warning(f'File logging is disabled: %s', error_message)    

def main()->int:
    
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
        logging.exception(f'Failed to process {args.type.upper()} file: {e}')
        print(f'Error: {e}')
        return 1

if __name__ == "__main__": 
    sys.exit(main())