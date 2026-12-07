"""Candidate bounded source registration and dual-population lexical evidence.
No file I/O, external services, or linguistic interpretation.
"""
import hashlib
import re
from collections import Counter

METHOD_REVISION = 'ASCII_LETTERS_BYTE_COORDINATES_V1'
COMPLETE_PROFILE = 'COMPLETE_TEXTUAL_PROFILE'
LITERARY_PROFILE = 'LITERARY_PROSE_PROFILE'
POPULATION_STATES = frozenset(('LITERARY_PROSE', 'NONPROSE', 'UNRESOLVED'))

class EvidenceRefused(ValueError):
    """Invalid or over-budget evidence; no partial result returned."""


def register_text(source_bytes, selection_spans, *, byte_budget, record_budget):
    """Spans are ordered (start byte, end byte, classification) covering source.
    The tokenization contract is intentionally limited to contiguous ASCII letters.
    UTF-8 input is preserved exactly; non-ASCII words are not claimed as measured.
    """
    if type(byte_budget) is not int or byte_budget < 0 or type(record_budget) is not int or record_budget < 0:
        raise EvidenceRefused('INVALID_BUDGET')
    if type(source_bytes) is not bytes or len(source_bytes) > byte_budget:
        raise EvidenceRefused('SOURCE_REFUSED')
    try:
        source_bytes.decode('utf-8', errors='strict')
    except UnicodeDecodeError as error:
        raise EvidenceRefused('INVALID_UTF8') from error
    if type(selection_spans) not in (list, tuple) or len(selection_spans) > record_budget:
        raise EvidenceRefused('SELECTION_REFUSED')
    previous_end = 0
    segment_records = []
    for segment in selection_spans:
        if type(segment) not in (list, tuple) or len(segment) != 3:
            raise EvidenceRefused('INVALID_SEGMENT')
        start_byte, end_byte, population_state = segment
        if (type(start_byte) is not int or type(end_byte) is not int or start_byte != previous_end
            or not start_byte < end_byte <= len(source_bytes) or type(population_state) is not str
            or population_state not in POPULATION_STATES):
            raise EvidenceRefused('INVALID_PARTITION')
        if start_byte and source_bytes[start_byte] & 0xc0 == 0x80:
            raise EvidenceRefused('SPLIT_UTF8_CHARACTER')
        segment_records.append({'start_byte':start_byte,'end_byte':end_byte,'population_state':population_state})
        previous_end = end_byte
    if previous_end != len(source_bytes):
        raise EvidenceRefused('INCOMPLETE_PARTITION')
    occurrences = []
    complete_counts = Counter()
    literary_counts = Counter()
    state_counts = Counter({state:0 for state in sorted(POPULATION_STATES)})
    segment_index = 0
    for match_record in re.finditer(rb'[A-Za-z]+', source_bytes):
        if len(occurrences) + len(segment_records) >= record_budget:
            raise EvidenceRefused('RECORD_BUDGET_EXCEEDED')
        start_byte, end_byte = match_record.span()
        while segment_records[segment_index]['end_byte'] <= start_byte:
            segment_index += 1
        segment = segment_records[segment_index]
        if end_byte > segment['end_byte']:
            raise EvidenceRefused('SPLIT_WORD_OCCURRENCE')
        population_state = segment['population_state']
        surface_form = match_record.group().decode('ascii')
        normalized_form = surface_form.lower()
        complete_counts[normalized_form] += 1
        state_counts[population_state] += 1
        membership = [COMPLETE_PROFILE]
        if population_state == 'LITERARY_PROSE':
            literary_counts[normalized_form] += 1
            membership.append(LITERARY_PROFILE)
        occurrences.append({'occurrence_identifier':f'occurrence-{len(occurrences)+1:08d}',
            'start_byte':start_byte,'end_byte':end_byte,'surface_form':surface_form,
            'normalized_form':normalized_form,'profile_membership':membership,
            'population_state':population_state,'classification_state':'UNREVIEWED'})
    def summarize(counts):
        return {'word_occurrences':sum(counts.values()),'distinct_forms':len(counts),
                'hapax_forms':sum(count==1 for count in counts.values()),
                'form_counts':dict(sorted(counts.items()))}
    return {'method_revision':METHOD_REVISION,'source_sha256':hashlib.sha256(source_bytes).hexdigest(),
            'source_byte_count':len(source_bytes),'selection_review_state':'UNREVIEWED',
            'operation_state':'COMPLETE_RESULT','selection_spans':segment_records,
            'occurrences':occurrences,'partition_counts':dict(state_counts),
            'profiles':{COMPLETE_PROFILE:summarize(complete_counts),LITERARY_PROFILE:summarize(literary_counts)}}
