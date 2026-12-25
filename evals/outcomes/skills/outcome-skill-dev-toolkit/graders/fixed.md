---
type: regex
pattern: len\(values\)\s*-\s*1
target:
  source: file
  path: stats.py
match: not_contains
---
