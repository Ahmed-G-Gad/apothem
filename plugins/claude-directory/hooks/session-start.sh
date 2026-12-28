#!/usr/bin/env bash
# When a session starts: gives Claude the working rules and the list of skills.
# It prints one text file of this plugin and does nothing else.
echo "The Apothem plugin's folder: ${CLAUDE_PLUGIN_ROOT}"
cat "${CLAUDE_PLUGIN_ROOT}/hooks/session-start.md"
