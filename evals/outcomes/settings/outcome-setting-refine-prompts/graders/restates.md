---
type: regex
pattern: \b(?:read|took|take|taking|interpret|assum|understood|treat|you mean|you want)[^\n]{0,200}(?:handler|app\.py)|(?:handler|app\.py)[^\n]{0,200}\b(?:read|took|take|taking|interpret|assum|understood|treat|you mean|you want)
flags: i
target: last_message
---
