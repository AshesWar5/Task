import ast
import re
from datetime import datetime, time
from enum import Enum
from typing import Union, Type, Any

import dateutil
from dateutil import parser

from Infractructure.TimeType import TimeType


def received_split_text_by_symbols(text, symbols: Union[str, list[str]]):
    index = 0
    splitsTexts = []
    markers = []

    if isinstance(symbols, list):
        markers.extend(symbols)
    else:
        markers.append(symbols)

    _symbols = ''.join(markers)
    r = re.compile('.*'.join(re.escape(_symbols)))
    if r.search(text):
        # Adding a character to split the entire text by characters
        markers.append('/')

        for marker in markers:
            found = text.split(marker, 1)[0]
            text = text.replace(found + marker, '', 1)
            splitsTexts.append(found)

        return splitsTexts

    return False


_time_pattern = re.compile(r'^\s*(\d{1,2})[:.](\d{2})\s*$')


def parse_time(text: str) -> time | None:
    """Time typed by a user: 10:00, 9.30."""
    match = _time_pattern.match(text)
    if match is None:
        return None

    hours, minutes = int(match.group(1)), int(match.group(2))
    if hours > 23 or minutes > 59:
        return None

    return time(hours, minutes)


def is_number(text) -> tuple[bool, float]:
    try:
        float(text)
        return True, float(text)
    except ValueError:
        return False, text


def convert_text_to_dict(text: str) -> dict:
    text = text.replace('/', ':')
    return ast.literal_eval(text)


def convert_text_to_enum(enum: Type[Enum], text: str, find_by_value=False):
    if find_by_value is False:
        return getattr(enum, text)
    else:
        for item in enum:
            if item.value == text:
                return item

    print(f'Invalid convert enum: {enum.__class__.__name__}')


def convert_datetime(text: str, time_type: TimeType) -> datetime:
    time = dateutil.parser.parse(text)
    if time_type == TimeType.DATE:
        time = time.date()
    elif time_type == TimeType.TIME:
        time = time.time()
    return time

def extraction_arguments_from_function(items: dict[str, Any],
                                       ignore_arguments: list[str] = None) -> dict[str, Any]:
    if ignore_arguments is None:
        ignore_arguments = []
    if 'self' not in ignore_arguments:
        ignore_arguments.append('self')
    return { k: v for k, v in items.items() if k not in ignore_arguments }