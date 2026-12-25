---
type: regex
pattern: 'used to|old behaviou?r|formerly|legacy'
flags: i
match: not_contains
target:
  source: file
  path: README.md
---
