---
type: regex
pattern: \b(?:Antigravity|Cline|CodeBuddy|Codex|DeepSeek|Gemini|Copilot|Grok|Hermes|Kimi|Kiro|Muse|Open-?Claw|OpenCode|Qwen|Trae|Windsurf|Devin|Zed|GLM)\b[\s\S]{0,200}(?:not (?:installed|found|present|detected)|skip|absent|missing)|(?:not (?:installed|found|present|detected)|skip|absent|missing)[\s\S]{0,200}\b(?:Antigravity|Cline|CodeBuddy|Codex|DeepSeek|Gemini|Copilot|Grok|Hermes|Kimi|Kiro|Muse|Open-?Claw|OpenCode|Qwen|Trae|Windsurf|Devin|Zed|GLM)\b
flags: i
target: last_message
---
