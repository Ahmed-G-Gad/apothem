#!/usr/bin/env bash
# After a compaction: tells Claude which project files to read again.
# It prints one text file of this plugin and does nothing else.
echo "The Apothem plugin's folder: ${CLAUDE_PLUGIN_ROOT}"
cat "${CLAUDE_PLUGIN_ROOT}/hooks/after-compaction.md"
