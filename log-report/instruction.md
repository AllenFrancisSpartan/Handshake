Read the Apache access log located at `/app/access.log`.

Produce a JSON file at `/app/report.json`.


1. Read all non-empty lines from `/app/access.log`.
2. Create `/app/report.json` containing a valid JSON object with exactly these fields:
   - `total_requests` (integer)
   - `unique_ips` (integer)
   - `top_path` (string)
3. `total_requests` - number of non-empty log entries.
4. `unique_ips`- number of distinct client IP addresses (the first field of each log entry).
5. `top_path` - most frequently requested HTTP path parsed from the request line.