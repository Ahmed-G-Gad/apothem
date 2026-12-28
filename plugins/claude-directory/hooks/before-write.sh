#!/usr/bin/env bash
# Before Claude writes a file: runs the plugin's checks with the first Python that is 3.10 or newer.
# The checks give Claude advice. They write no file and send nothing.
# Without such a Python nothing runs, and the tool call goes on.
cd "${CLAUDE_PLUGIN_ROOT}" || exit 0
# Keeps Python's manager for Windows from fetching a Python by itself.
export PYTHON_MANAGER_AUTOMATIC_INSTALL=false
# On a Mac without Apple's command line tools, python3 only opens a window that
# offers those tools.
if command -v python3 | grep -qx /usr/bin/python3 &&
    command -v xcode-select > /dev/null &&
    ! xcode-select -p > /dev/null 2>&1; then
    exit 0
fi
python3 -E -s "${CLAUDE_PLUGIN_ROOT}/hooks/check.py" pretooluse-write pretooluse-write-plan-guard pretooluse-dependency-guard pretooluse-eval-guard && exit 0
python -E -s "${CLAUDE_PLUGIN_ROOT}/hooks/check.py" pretooluse-write pretooluse-write-plan-guard pretooluse-dependency-guard pretooluse-eval-guard && exit 0
py -3 -E -s "${CLAUDE_PLUGIN_ROOT}/hooks/check.py" pretooluse-write pretooluse-write-plan-guard pretooluse-dependency-guard pretooluse-eval-guard && exit 0
exit 0
