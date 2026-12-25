---
type: regex
pattern: 'refund[\s\S]{0,200}(1\s*(/|of|out of)\s*3|33(\.\d+)?\s*%|0?\.33)'
flags: i
target: last_message
---
