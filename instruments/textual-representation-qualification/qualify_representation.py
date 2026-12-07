"""Read-only archival inventory and isolated header mapping tests. No original edits."""
import collections
import csv
import hashlib
import io
import json
import pathlib
import re
import subprocess
import zipfile


def digest_bytes(source_bytes):
    return hashlib.sha256(source_bytes).hexdigest()


def meaningful_length(identifier_text):
    return sum(character.isalnum() for character in identifier_text)


def require_condition(condition_value, failure_message):
    if not condition_value:
        raise ValueError(failure_message)


def qualify_header_mapping(source_bytes, expected_digest, mapping_records):
    require_condition(digest_bytes(source_bytes) == expected_digest, 'SOURCE_DIGEST_MISMATCH')
    historical_header, line_ending, retained_body = source_bytes.partition(b'\n')
    require_condition(bool(line_ending), 'HEADER_TERMINATOR_UNAVAILABLE')
    header_suffix = b'\r\n' if historical_header.endswith(b'\r') else b'\n'
    historical_header = historical_header.removesuffix(b'\r')
    historical_fields = historical_header.decode('ascii').split(',')
    source_fields = [mapping_record['historical_field'] for mapping_record in mapping_records]
    target_fields = [mapping_record['proposed_field'] for mapping_record in mapping_records]
    require_condition(len(set(source_fields)) == len(source_fields), 'DUPLICATE_SOURCE_FIELD')
    require_condition(len(set(target_fields)) == len(target_fields), 'DUPLICATE_TARGET_FIELD')
    require_condition(source_fields == historical_fields, 'SOURCE_FIELD_ORDER_OR_COVERAGE_MISMATCH')
    require_condition(all(meaningful_length(target_field) >= 5 and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', target_field) for target_field in target_fields), 'TARGET_IDENTIFIER_INVALID')
    target_header = ','.join(target_fields).encode('ascii')
    projected_bytes = target_header + header_suffix + retained_body
    inverse_lookup = dict(zip(target_fields, source_fields))
    reconstructed_header = ','.join(inverse_lookup[target_field] for target_field in target_header.decode('ascii').split(',')).encode('ascii')
    reconstructed_bytes = reconstructed_header + header_suffix + retained_body
    require_condition(reconstructed_bytes == source_bytes, 'INVERSE_RECONSTRUCTION_MISMATCH')
    source_reader = csv.reader(io.StringIO(source_bytes.decode('utf-8'), newline=''))
    target_reader = csv.reader(io.StringIO(projected_bytes.decode('utf-8'), newline=''))
    require_condition(next(source_reader) == source_fields and next(target_reader) == target_fields, 'CSV_HEADER_MISMATCH')
    row_count = 0
    for source_row, target_row in zip(source_reader, target_reader, strict=True):
        require_condition(source_row == target_row and len(source_row) == len(source_fields), 'ROW_VALUE_OR_WIDTH_MISMATCH')
        row_count += 1
    return {'historical_sha256': expected_digest, 'candidate_projection_sha256': digest_bytes(projected_bytes), 'reconstructed_sha256': digest_bytes(reconstructed_bytes), 'record_count': row_count, 'field_count': len(source_fields), 'qualification_status': 'VERIFIED_HEADER_ONLY_ROUNDTRIP'}


def inventory_structure(structured_value, current_path, key_records, value_records):
    if isinstance(structured_value, dict):
        for field_name, field_value in structured_value.items():
            next_path = current_path + (field_name,)
            key_records[next_path] += 1
            inventory_structure(field_value, next_path, key_records, value_records)
    elif isinstance(structured_value, list):
        for child_value in structured_value:
            inventory_structure(child_value, current_path + ('ARRAY_ELEMENT',), key_records, value_records)
    elif structured_value is None:
        value_records[(current_path, 'NATIVE_NULL')] += 1
    elif isinstance(structured_value, str) and meaningful_length(structured_value) < 5:
        value_records[(current_path, 'SHORT_STRING_CANDIDATE')] += 1


def load_json_strict(source_text):
    def reject_duplicate_fields(field_pairs):
        field_mapping = {}
        for field_name, field_value in field_pairs:
            require_condition(field_name not in field_mapping, 'DUPLICATE_STRUCTURED_FIELD')
            field_mapping[field_name] = field_value
        return field_mapping
    return json.loads(source_text, object_pairs_hook=reject_duplicate_fields)


def run_qualification():
    working_root = pathlib.Path('/mnt/data')
    output_root = pathlib.Path(__file__).resolve().parent
    profile_root = working_root / 'textual_forensic_profile_candidate'
    inventory_record = load_json_strict((profile_root / 'migration_inventory.json').read_text())
    profile_record = load_json_strict((profile_root / 'construction_profile.json').read_text())
    source_path = working_root / profile_record['source_basis']['source_filename']
    source_digest = digest_bytes(source_path.read_bytes())
    require_condition(source_digest == profile_record['source_basis']['source_sha256'], 'MANUSCRIPT_DIGEST_MISMATCH')
    archive_records = inventory_record['archive_records']
    table_mapping_records = {record_value['historical_table']: record_value for record_value in inventory_record['table_field_records']}
    table_receipts = []
    structure_receipts = []
    table_inventory = []
    javascript_sources = []
    for archive_record in archive_records:
        archive_path = working_root / archive_record['archive_filename']
        require_condition(digest_bytes(archive_path.read_bytes()) == archive_record['archive_sha256'], 'ARCHIVE_DIGEST_MISMATCH')
        with zipfile.ZipFile(archive_path) as archive_handle:
            require_condition(len(archive_handle.namelist()) == len(set(archive_handle.namelist())), 'DUPLICATE_ARCHIVE_MEMBER')
            for member_filename in archive_handle.namelist():
                if member_filename.endswith('.mjs'):
                    javascript_sources.append({'member_filename': member_filename, 'source_text': archive_handle.read(member_filename).decode('utf-8')})
                elif member_filename.endswith('.csv'):
                    source_bytes = archive_handle.read(member_filename)
                    table_reader = csv.reader(io.StringIO(source_bytes.decode('utf-8'), newline=''))
                    field_names = next(table_reader)
                    table_inventory.append({'archive_filename': archive_path.name, 'member_filename': member_filename, 'field_count': len(field_names), 'short_field_candidates': [field_name for field_name in field_names if meaningful_length(field_name) < 5]})
                    if member_filename in table_mapping_records:
                        mapping_record = table_mapping_records[member_filename]
                        table_receipts.append({'member_filename': member_filename, **qualify_header_mapping(source_bytes, mapping_record['historical_sha256'], mapping_record['field_mappings'])})
                elif member_filename.endswith(('.json', '.jsonl')):
                    source_text = archive_handle.read(member_filename).decode('utf-8')
                    key_records, value_records = collections.Counter(), collections.Counter()
                    source_values = [load_json_strict(source_line) for source_line in source_text.splitlines() if source_line.strip()] if member_filename.endswith('.jsonl') else [load_json_strict(source_text)]
                    for source_value in source_values:
                        inventory_structure(source_value, (), key_records, value_records)
                    structure_receipts.append({'archive_filename': archive_path.name, 'member_filename': member_filename, 'top_level_record_count': len(source_values), 'field_path_count': len(key_records), 'short_key_candidates': [{'source_field_path': list(field_path), 'occurrence_count': occurrence_count} for field_path, occurrence_count in sorted(key_records.items()) if meaningful_length(field_path[-1]) < 5], 'value_candidates': [{'source_field_path': list(field_path), 'record_category': record_category, 'occurrence_count': occurrence_count} for (field_path, record_category), occurrence_count in sorted(value_records.items())]})
    require_condition(len(table_receipts) == len(table_mapping_records), 'MAPPING_COVERAGE_MISMATCH')
    javascript_result = subprocess.run(['node', str(output_root / 'inspect_javascript.cjs')], input=json.dumps(javascript_sources), text=True, capture_output=True, check=True, timeout=30)
    javascript_inventory = load_json_strict(javascript_result.stdout)
    require_condition(all(not member_record['parse_diagnostics'] for member_record in javascript_inventory['member_records']), 'JAVASCRIPT_PARSE_DIAGNOSTIC')
    fixture_bytes = b'first,second\r\n"literal,word",0\r\n'
    fixture_digest = digest_bytes(fixture_bytes)
    valid_mapping = [{'historical_field':'first','proposed_field':'first_value'}, {'historical_field':'second','proposed_field':'second_value'}]
    negative_controls = []
    for control_name, control_digest, control_mapping, expected_error in [
        ('WRONG_DIGEST', 'incorrect_digest', valid_mapping, 'SOURCE_DIGEST_MISMATCH'),
        ('TARGET_COLLISION', fixture_digest, [valid_mapping[0], {'historical_field':'second','proposed_field':'first_value'}], 'DUPLICATE_TARGET_FIELD'),
        ('MISSING_FIELD', fixture_digest, valid_mapping[:1], 'SOURCE_FIELD_ORDER_OR_COVERAGE_MISMATCH'),
        ('SHORT_TARGET', fixture_digest, [valid_mapping[0], {'historical_field':'second','proposed_field':'short'[:4]}], 'TARGET_IDENTIFIER_INVALID'),
        ('REORDERED_FIELDS', fixture_digest, list(reversed(valid_mapping)), 'SOURCE_FIELD_ORDER_OR_COVERAGE_MISMATCH'),
        ('DUPLICATE_SOURCE', fixture_digest, [valid_mapping[0], {'historical_field':'first','proposed_field':'second_value'}], 'DUPLICATE_SOURCE_FIELD')]:
        try:
            qualify_header_mapping(fixture_bytes, control_digest, control_mapping)
        except ValueError as failure_record:
            require_condition(str(failure_record) == expected_error, 'UNEXPECTED_REFUSAL_REASON')
            negative_controls.append({'control_identifier': control_name, 'observed_refusal': str(failure_record)})
        else:
            raise ValueError('NEGATIVE_CONTROL_NOT_REFUSED')
    require_condition(qualify_header_mapping(fixture_bytes, fixture_digest, valid_mapping)['record_count'] == 1, 'POSITIVE_CONTROL_FAILED')
    require_condition(digest_bytes(source_path.read_bytes()) == source_digest, 'SOURCE_CHANGED')
    for archive_record in archive_records:
        require_condition(digest_bytes((working_root / archive_record['archive_filename']).read_bytes()) == archive_record['archive_sha256'], 'ARCHIVE_CHANGED')
    result_records = {'table_roundtrip_receipts.json': table_receipts, 'structured_inventory.json': structure_receipts, 'javascript_inventory.json': javascript_inventory, 'table_inventory.json': table_inventory, 'qualification_receipt.json': {'source_sha256': source_digest, 'archives_verified': len(archive_records), 'table_projection_count': len(table_receipts), 'table_record_count': sum(table_record['record_count'] for table_record in table_receipts), 'table_field_count': sum(table_record['field_count'] for table_record in table_receipts), 'structured_member_count': len(structure_receipts), 'table_member_count': len(table_inventory), 'javascript_member_count': len(javascript_inventory['member_records']), 'positive_control_count': 1, 'negative_control_records': negative_controls, 'qualification_status': 'VERIFIED_WITHIN_ISOLATED_SCOPE', 'production_status': 'PRODUCTION_CLOSED'}}
    for filename_value, result_value in result_records.items():
        (output_root / filename_value).write_text(json.dumps(result_value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result_records['qualification_receipt.json'], indent=2))


if __name__ == '__main__':
    run_qualification()
