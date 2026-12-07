"""Standalone streaming representation qualification; no source writes."""
import argparse
import csv
import io
import json
import pathlib
import sys
from qualify_representation import load_json_strict
from streaming import BYTE_LIMIT, stream_header, stream_structure

MAPPING_BYTE_LIMIT = 1_048_576


def read_mapping(file_path):
    with pathlib.Path(file_path).open('rb') as source_handle:
        mapping_bytes = source_handle.read(MAPPING_BYTE_LIMIT + 1)
    if len(mapping_bytes) > MAPPING_BYTE_LIMIT:
        raise ValueError('MAPPING_METADATA_BUDGET_EXCEEDED')
    return load_json_strict(mapping_bytes.decode('utf-8'))


def header_receipt(source_bytes, expected_digest, mapping_records):
    return stream_header(io.BytesIO(source_bytes), expected_digest, mapping_records)


def structured_receipt(source_bytes):
    return stream_structure(io.BytesIO(source_bytes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command_name', required=True)
    header_command = commands.add_parser('header')
    header_command.add_argument('source_path')
    header_command.add_argument('mapping_path')
    header_command.add_argument('expected_digest')
    structure_command = commands.add_parser('structure')
    structure_command.add_argument('source_path')
    arguments = parser.parse_args()
    try:
        with pathlib.Path(arguments.source_path).open('rb') as source_handle:
            if arguments.command_name == 'header':
                receipt = stream_header(source_handle, arguments.expected_digest, read_mapping(arguments.mapping_path))
            else:
                receipt = stream_structure(source_handle)
        print(json.dumps(receipt, allow_nan=False, sort_keys=True))
        return 0
    except (ValueError, OSError, RecursionError, OverflowError, csv.Error) as failure:
        print(json.dumps({'operation_state':'OPERATION_REFUSED', 'failure_type':type(failure).__name__, 'failure_reason':str(failure)}, ensure_ascii=True), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
