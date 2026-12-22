# Timestamp Export Check

Compare one expected timestamp and the text captured from a database grid, CSV or JSON export. The tool treats offset loss, changed instant, and changed stored offset as distinct. It compares up to nine fractional digits without rounding through a float. With two offset-free values it compares local fields without assigning a zone.

    python timestamp_export_check.py "2024-01-02 03:04:05.1234567 +05:30" "2024-01-02 03:04:05.123456"
    python -B -m unittest -v

The example fails because the observed value lost its offset. To see fractional precision checked independently, keep +05:30 in the observed value: removing the seventh digit still fails. Use --allow-rezone only if the export intentionally normalizes both values to the same instant in different offsets. It never allows an offset to disappear.

Exit 0 means match, 1 means difference, 2 means invalid input. Gregorian calendar dates, numeric offsets or Z, and a space or T separator are accepted; leap seconds, timezone names, unknown -00:00 offsets and fractions beyond nine digits are not. The tool does not connect to a database, read a whole dataset or import files. A test case is modeled on [manydb #162](https://github.com/manydb/engine/issues/162).
