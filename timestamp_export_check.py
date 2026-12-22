"""Compare known timestamp values without dropping offsets or nanoseconds."""
import argparse
from datetime import datetime
import re
import sys

STAMP = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})[T ]([0-9]{2}:[0-9]{2}:[0-9]{2})"
                   r"(?:\.([0-9]{1,9}))?(?: ?(Z|[+-][0-9]{2}:[0-9]{2}))?")
NS = 1_000_000_000
EPOCH = datetime(1970, 1, 1)


def parse(value):
    token = STAMP.fullmatch(value)
    if token is None:
        raise ValueError("expected date and time with up to nine fraction digits")
    date, clock, fraction, zone = token.groups()
    age = datetime.fromisoformat(date + "T" + clock) - EPOCH
    wall = (age.days * 86400 + age.seconds) * NS + int((fraction or "").ljust(9, "0"))
    offset = None
    if zone == "Z":
        offset = 0
    elif zone:
        hour, minute = map(int, zone[1:].split(":"))
        if hour > 23 or minute > 59 or zone == "-00:00":
            raise ValueError("invalid or unknown offset")
        offset = (hour * 60 + minute) * (-1 if zone[0] == "-" else 1)
    return wall, offset


def compare(expected, actual, rezone=False):
    a, oa = expected
    b, ob = actual
    if (oa is None) != (ob is None):
        yield "expected and observed do not have the same offset presence"
        return
    if oa is None:
        if a != b:
            yield "local calendar time or fractional seconds changed"
        return
    if a - oa * 60 * NS != b - ob * 60 * NS:
        yield "UTC instant changed"
    if oa != ob and not rezone:
        yield "recorded UTC offset changed"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--allow-rezone", action="store_true", help="allow equivalent instant with a different explicit offset")
    p.add_argument("expected")
    p.add_argument("observed")
    args = p.parse_args()
    try:
        differences = list(compare(parse(args.expected), parse(args.observed), args.allow_rezone))
    except ValueError as error:
        p.error(str(error))
    if differences:
        print("\n".join(differences), file=sys.stderr)
        return 1
    print("Timestamp matches.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
