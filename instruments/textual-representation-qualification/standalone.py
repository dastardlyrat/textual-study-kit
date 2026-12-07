"""Standalone read-only adapter for historical representation instruments."""
import argparse
import collections
import json
import pathlib
import re
import sys
from qualify_representation import qualify_header_mapping, load_json_strict, inventory_structure, digest_bytes

BYTE_LIMIT = 1048576
FIELD_LIMIT = 256


def read_bounded(file_path):
    with pathlib.Path(file_path).open('rb') as source_handle:
        source_bytes = source_handle.read(BYTE_LIMIT + 1)
    if len(source_bytes) > BYTE_LIMIT:
        raise ValueError('BYTE_BUDGET_EXCEEDED')
    return source_bytes


def header_receipt(source_bytes, expected_digest, mapping_records):
    if type(source_bytes) is not bytes or len(source_bytes) > BYTE_LIMIT:
        raise ValueError('SOURCE_REFUSED')
    if type(expected_digest) is not str or not re.fullmatch('[0-9a-f]{64}', expected_digest):
        raise ValueError('INVALID_EXPECTED_DIGEST')
    if type(mapping_records) is not list or not 1 <= len(mapping_records) <= FIELD_LIMIT:
        raise ValueError('MAPPING_REFUSED')
    for mapping_record in mapping_records:
        if type(mapping_record) is not dict or set(mapping_record) != {'historical_field', 'proposed_field'}:
            raise ValueError('INVALID_MAPPING_RECORD')
        if any(type(field_value) is not str or not 1 <= len(field_value) <= 256 for field_value in mapping_record.values()):
            raise ValueError('INVALID_FIELD_VALUE')
    return qualify_header_mapping(source_bytes, expected_digest, mapping_records)


def structured_receipt(source_bytes):
    if type(source_bytes) is not bytes or len(source_bytes) > BYTE_LIMIT:
        raise ValueError('SOURCE_REFUSED')
    source_value = load_json_strict(source_bytes.decode('utf-8'))
    key_records, value_records = collections.Counter(), collections.Counter()
    inventory_structure(source_value, (), key_records, value_records)
    return {'source_sha256': digest_bytes(source_bytes), 'field_path_count': len(key_records),
            'native_null_occurrences': sum(count for (field_path, category), count in value_records.items() if category == 'NATIVE_NULL'),
            'short_string_candidates': sum(count for (field_path, category), count in value_records.items() if category == 'SHORT_STRING_CANDIDATE'),
            'qualification_status': 'OBSERVED_VALUE'}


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
        source_bytes = read_bounded(arguments.source_path)
        if arguments.command_name == 'header':
            mapping_records = load_json_strict(read_bounded(arguments.mapping_path).decode('utf-8'))
            receipt = header_receipt(source_bytes, arguments.expected_digest, mapping_records)
        else:
            receipt = structured_receipt(source_bytes)
        print(json.dumps(receipt, allow_nan=False, sort_keys=True))
        return 0
    except (ValueError, OSError, RecursionError, OverflowError) as failure:
        print(json.dumps({'operation_state': 'OPERATION_REFUSED', 'failure_type': type(failure).__name__}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
