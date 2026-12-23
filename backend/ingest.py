"""Read newline-delimited engine JSON from stdin; never run capture as root here."""
import json
import sys
from app import init, store

if __name__ == '__main__':
    init()
    for line in sys.stdin:
        try:
            record = json.loads(line)
            if not isinstance(record, dict):
                raise ValueError('Expected JSON object')
            store(record)
        except (ValueError, KeyError, TypeError) as exc:
            print(f'Skipped invalid record: {exc}', file=sys.stderr)
