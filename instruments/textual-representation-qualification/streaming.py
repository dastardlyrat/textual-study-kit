"""Streaming, read-only representation receipts; standard library only."""
import csv
import hashlib
import io
import json
import re

BYTE_LIMIT = 250_000_000
BLOCK_SIZE = 65_536
RECORD_LIMIT = 1_048_576
FIELD_LIMIT = 256
DEPTH_LIMIT = 128
PATH_LIMIT = 100_000
KEY_LIMIT = 4096


class LimitedReader(io.RawIOBase):
    def __init__(self, source_handle, byte_limit=BYTE_LIMIT, initial_bytes=b'', digests=()):
        if type(byte_limit) is not int or not len(initial_bytes) <= byte_limit <= BYTE_LIMIT:
            raise ValueError('INVALID_BYTE_LIMIT')
        self.source_handle = source_handle
        self.byte_limit = byte_limit
        self.byte_count = len(initial_bytes)
        self.digests = digests

    def readable(self):
        return True

    def readinto(self, destination):
        requested = min(len(destination), BLOCK_SIZE, self.byte_limit - self.byte_count + 1)
        source_bytes = self.source_handle.read(requested)
        if len(source_bytes) + self.byte_count > self.byte_limit:
            raise ValueError('BYTE_BUDGET_EXCEEDED')
        destination[:len(source_bytes)] = source_bytes
        self.byte_count += len(source_bytes)
        for digest in self.digests:
            digest.update(source_bytes)
        return len(source_bytes)


def text_stream(source_handle, byte_limit, initial_bytes, digests):
    reader = LimitedReader(source_handle, byte_limit, initial_bytes, digests)
    return reader, io.TextIOWrapper(io.BufferedReader(reader, BLOCK_SIZE), encoding='utf-8', errors='strict', newline='')


class RecordLines:
    def __init__(self, text_handle):
        self.text_handle = text_handle
        self.record_length = 0

    def __iter__(self):
        return self

    def __next__(self):
        line_text = self.text_handle.readline(RECORD_LIMIT - self.record_length + 1)
        if not line_text:
            raise StopIteration
        self.record_length += len(line_text)
        if self.record_length > RECORD_LIMIT:
            raise ValueError('CSV_RECORD_BUDGET_EXCEEDED')
        return line_text


def stream_header(source_handle, expected_digest, mapping_records, byte_limit=BYTE_LIMIT):
    if type(byte_limit) is not int or not 0 <= byte_limit <= BYTE_LIMIT:
        raise ValueError('INVALID_BYTE_LIMIT')
    if type(expected_digest) is not str or not re.fullmatch('[0-9a-f]{64}', expected_digest):
        raise ValueError('INVALID_EXPECTED_DIGEST')
    if type(mapping_records) is not list or not 1 <= len(mapping_records) <= FIELD_LIMIT:
        raise ValueError('MAPPING_REFUSED')
    for record in mapping_records:
        if type(record) is not dict or set(record) != {'historical_field', 'proposed_field'} or any(type(value) is not str or not 1 <= len(value) <= 256 for value in record.values()):
            raise ValueError('INVALID_MAPPING_RECORD')
    header_bytes = source_handle.readline(min(RECORD_LIMIT, byte_limit) + 1)
    if len(header_bytes) > byte_limit or len(header_bytes) > RECORD_LIMIT:
        raise ValueError('HEADER_BUDGET_EXCEEDED')
    if not header_bytes.endswith(b'\n'):
        raise ValueError('HEADER_TERMINATOR_UNAVAILABLE')
    suffix = b'\r\n' if header_bytes.endswith(b'\r\n') else b'\n'
    historical = header_bytes[:-len(suffix)].decode('ascii').split(',')
    if next(csv.reader([header_bytes.decode('ascii')], strict=True)) != historical:
        raise ValueError('CSV_HEADER_MISMATCH')
    targets = [record['proposed_field'] for record in mapping_records]
    sources = [record['historical_field'] for record in mapping_records]
    if sources != historical or len(set(sources)) != len(sources) or len(set(targets)) != len(targets):
        raise ValueError('MAPPING_COLLISION_OR_COVERAGE')
    if any(not re.fullmatch('[A-Za-z][A-Za-z0-9_]*', target) or sum(character.isalnum() for character in target) < 5 for target in targets):
        raise ValueError('TARGET_IDENTIFIER_INVALID')
    projected = ','.join(targets).encode('ascii') + suffix
    inverse = dict(zip(targets, sources))
    reconstructed = ','.join(inverse[target] for target in targets).encode('ascii') + suffix
    if reconstructed != header_bytes:
        raise ValueError('INVERSE_RECONSTRUCTION_MISMATCH')
    source_hash, projection_hash, inverse_hash = (hashlib.sha256(value) for value in (header_bytes, projected, reconstructed))
    reader, text_handle = text_stream(source_handle, byte_limit, header_bytes, (source_hash, projection_hash, inverse_hash))
    row_count = 0
    with text_handle:
        lines = RecordLines(text_handle)
        previous_limit = csv.field_size_limit(RECORD_LIMIT)
        try:
            for row in csv.reader(lines, strict=True):
                if len(row) != len(sources):
                    raise ValueError('ROW_WIDTH_MISMATCH')
                row_count += 1
                lines.record_length = 0
        finally:
            csv.field_size_limit(previous_limit)
    if source_hash.hexdigest() != expected_digest or inverse_hash.hexdigest() != expected_digest:
        raise ValueError('SOURCE_DIGEST_MISMATCH')
    return {'historical_sha256':expected_digest, 'candidate_projection_sha256':projection_hash.hexdigest(), 'reconstructed_sha256':inverse_hash.hexdigest(), 'record_count':row_count, 'field_count':len(sources), 'source_byte_count':reader.byte_count, 'qualification_status':'VERIFIED_HEADER_ONLY_ROUNDTRIP'}


class JsonInventory:
    """Recursive streaming grammar, retaining only keys, paths and one token."""
    def __init__(self, text_handle):
        self.text_handle = text_handle
        self.buffer = ''
        self.position = 0
        self.paths = set()
        self.path_storage = 0
        self.key_storage = 0
        self.null_count = 0
        self.short_count = 0

    def peek(self):
        if self.position == len(self.buffer):
            self.buffer = self.text_handle.read(BLOCK_SIZE)
            self.position = 0
        return self.buffer[self.position:self.position+1]

    def take(self):
        character = self.peek()
        if not character:
            raise ValueError('UNEXPECTED_JSON_END')
        self.position += 1
        return character

    def skip(self):
        while self.peek() in (' ', '\t', '\r', '\n'):
            self.position += 1

    def expect(self, expected):
        if self.take() != expected:
            raise ValueError('INVALID_JSON_SYNTAX')

    def string(self, limit):
        self.expect('"')
        pieces = ['"']
        escaped = False
        for counter in range(limit):
            character = self.take()
            pieces.append(character)
            if character == '"' and not escaped:
                return json.loads(''.join(pieces))
            if character == '\\' and not escaped:
                escaped = True
            else:
                escaped = False
        raise ValueError('JSON_TOKEN_BUDGET_EXCEEDED')

    def value(self, path=(), depth=0):
        if depth > DEPTH_LIMIT:
            raise ValueError('JSON_DEPTH_BUDGET_EXCEEDED')
        self.skip()
        character = self.peek()
        if character == '{':
            self.take()
            self.skip()
            keys = set()
            if self.peek() == '}':
                self.take()
                return
            while True:
                key = self.string(KEY_LIMIT)
                if key in keys:
                    raise ValueError('DUPLICATE_STRUCTURED_FIELD')
                keys.add(key)
                self.key_storage += len(key) + 64
                if self.key_storage > 16_777_216 or len(keys) > PATH_LIMIT:
                    raise ValueError('JSON_OBJECT_KEY_BUDGET_EXCEEDED')
                child = path + (key,)
                if child not in self.paths:
                    self.path_storage += sum(len(part) + 16 for part in child) + 64
                    if self.path_storage > 16_777_216:
                        raise ValueError('JSON_PATH_STORAGE_BUDGET_EXCEEDED')
                    self.paths.add(child)
                if len(self.paths) > PATH_LIMIT:
                    raise ValueError('JSON_PATH_BUDGET_EXCEEDED')
                self.skip()
                self.expect(':')
                self.value(child, depth+1)
                self.skip()
                separator = self.take()
                if separator == '}':
                    self.key_storage -= sum(len(item) + 64 for item in keys)
                    return
                if separator != ',':
                    raise ValueError('INVALID_JSON_SYNTAX')
                self.skip()
        elif character == '[':
            self.take()
            self.skip()
            if self.peek() == ']':
                self.take()
                return
            while True:
                self.value(path+('ARRAY_ELEMENT',), depth+1)
                self.skip()
                separator = self.take()
                if separator == ']':
                    return
                if separator != ',':
                    raise ValueError('INVALID_JSON_SYNTAX')
        elif character == '"':
            if sum(letter.isalnum() for letter in self.string(RECORD_LIMIT)) < 5:
                self.short_count += 1
        elif character in ('n','t','f'):
            literal = {'n':'null','t':'true','f':'false'}[character]
            for expected in literal:
                self.expect(expected)
            self.null_count += int(literal == 'null')
        else:
            pieces = []
            while self.peek() and self.peek() in '-+0123456789.eE':
                pieces.append(self.take())
                if len(pieces) > RECORD_LIMIT:
                    raise ValueError('JSON_TOKEN_BUDGET_EXCEEDED')
            if not re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?', ''.join(pieces)):
                raise ValueError('INVALID_JSON_NUMBER')


def stream_structure(source_handle, byte_limit=BYTE_LIMIT):
    digest = hashlib.sha256()
    reader, text_handle = text_stream(source_handle, byte_limit, b'', (digest,))
    with text_handle:
        inventory = JsonInventory(text_handle)
        inventory.value()
        inventory.skip()
        if inventory.peek():
            raise ValueError('TRAILING_JSON_CONTENT')
    return {'source_sha256':digest.hexdigest(), 'source_byte_count':reader.byte_count, 'field_path_count':len(inventory.paths), 'native_null_occurrences':inventory.null_count, 'short_string_candidates':inventory.short_count, 'qualification_status':'OBSERVED_VALUE'}
