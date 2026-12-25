#!/usr/bin/env node

// npx launcher for the Apothem CLI.
//
// Locates a Python 3.10+ interpreter, points PYTHONPATH at the package's
// source tree (vendored dependencies first, then the engine), and executes
// `python -m apothem` with the caller's arguments. The engine requires the
// `click` and `rich` Python packages to be importable; every other runtime
// dependency ships vendored inside the tree. The engine entry point checks
// for click and rich itself, using the standard library only, and prints the
// exact pip command for the interpreter (or a JSON error under --json), so
// every channel reports a missing prerequisite the same way.

import { spawnSync } from "node:child_process";
import { accessSync, constants, statSync } from "node:fs";
import { delimiter, isAbsolute, join } from "node:path";
import { fileURLToPath } from "node:url";

const MIN_PYTHON = [3, 10];

const packageRoot = fileURLToPath(new URL("..", import.meta.url));
const vendorPath = join(packageRoot, "src", "apothem", "_vendor");
const sourcePath = join(packageRoot, "src");

// The current folder must never shadow the engine's modules. Python puts ''
// (the working directory) first on sys.path for `-c`, and `-m` puts the working
// directory there, so a `click.py`, `rich/` or `apothem/` in the folder the
// user runs from would run instead of the real package. `-P` / PYTHONSAFEPATH
// does not exist on Python 3.10, and `-I` would also drop PYTHONPATH and the
// user site (where click and rich may be installed). So: PYTHONSAFEPATH=1 keeps
// 3.11+ from adding the folder, and every start drops a leading '' itself.
// Only sys.path changes; the working directory and the arguments are untouched.
const dropCwdFromPath =
  "import sys; sys.path[:1] = [] if sys.path[:1] == [''] else sys.path[:1]; ";
const engineProgram =
  dropCwdFromPath +
  "import runpy; runpy.run_module('apothem', run_name='__main__', alter_sys=True)";

// The probe both enforces the version floor and rejects the Microsoft Store
// launcher shims (zero-byte stubs under AppData\Local\Microsoft\WindowsApps).
// Those stubs satisfy `python`/`py` on PATH but, when executed, open the Store
// install page instead of running Python — every other entry path (install.sh
// via hooks/lib/find-python.sh, install.ps1) already rejects them. `sys.executable`
// is printed so a real interpreter can be distinguished from a shim by path.
const versionProbe =
  dropCwdFromPath +
  `sys.exit(1) if sys.version_info[:2] < (${MIN_PYTHON[0]}, ${MIN_PYTHON[1]}) else ` +
  "print(sys.executable or '')";

// An empty or relative PYTHONPATH entry (`:/x`, `/x:`, `.`) means the current
// folder to Python, so only the user's full-path entries are passed on. On
// Windows an entry is kept only when it starts with a drive letter and a
// separator (`C:\` or `C:/`) or with two separators (a network path); a
// rooted `\lib` or a drive-relative `C:lib` is dropped, because each still
// depends on the current folder or drive. Elsewhere it must start with `/`.
// This applies to the interpreter probe as well as to the engine run.
const fullPathEntry =
  process.platform === "win32"
    ? /^([A-Za-z]:[\\/]|[\\/]{2})/
    : /^\//;
/** The user's own PYTHONPATH, with only its full-path entries. */
const userPythonPath = (process.env.PYTHONPATH || "")
  .split(delimiter)
  .filter((entry) => entry && fullPathEntry.test(entry));

/** True when a resolved interpreter path is a Microsoft Store launcher shim. */
function isWindowsAppsShim(execPath) {
  return /[\\/]Microsoft[\\/]WindowsApps[\\/]/i.test(execPath);
}

// A bare program name is looked up here, never by the operating system. On
// Windows, starting `python3` by name checks the current folder before PATH
// (unless NoDefaultCurrentDirectoryInExePath is set), so a python3.exe in the
// folder the user runs from would start before any check. Elsewhere an empty
// PATH entry stands for the current folder. Only full-path PATH entries are
// searched, and the program found is started by its full path. On Windows a
// name is tried with .com and .exe, the forms that run without a shell.
const windows = process.platform === "win32";
const fullPathDir = windows ? /^([A-Za-z]:[\\/]|[\\/]{2})/ : /^\//;

/** True when `path` is a file this process may run. */
function isProgram(path) {
  try {
    if (!statSync(path).isFile()) {
      return false;
    }
    if (!windows) {
      accessSync(path, constants.X_OK);
    }
    return true;
  } catch {
    return false;
  }
}

/** The full path of the program `name`, or null; see above. */
function resolveProgram(name) {
  if (/[\\/]/.test(name)) {
    // A path is used only when it is a full one: a relative path depends on
    // the current folder.
    return fullPathDir.test(name) && isAbsolute(name) && isProgram(name) ? name : null;
  }
  const names = windows && !/\.(com|exe)$/i.test(name) ? [`${name}.com`, `${name}.exe`] : [name];
  for (const dir of (process.env.PATH || "").split(delimiter)) {
    if (!dir || !fullPathDir.test(dir)) {
      continue;
    }
    for (const candidate of names) {
      const path = join(dir, candidate);
      if (isProgram(path)) {
        return path;
      }
    }
  }
  return null;
}

/** Interpreter candidates, ordered; each is [command, ...leading args]. */
const candidates = [];
if (process.env.APOTHEM_PYTHON) {
  candidates.push([process.env.APOTHEM_PYTHON]);
}
candidates.push(["python3"], ["python"], ["py", "-3"]);

/**
 * True when `candidate` starts a Python this launcher can use. Its program name
 * is replaced by the full path that was found.
 */
function probe(candidate) {
  const resolved = resolveProgram(candidate[0]);
  if (!resolved) {
    return false;
  }
  candidate[0] = resolved;
  const [command, ...lead] = candidate;
  const result = spawnSync(command, [...lead, "-c", versionProbe], {
    encoding: "utf8",
    env: {
      ...process.env,
      PYTHONSAFEPATH: "1",
      PYTHONPATH: userPythonPath.join(delimiter),
    },
  });
  if (result.status !== 0) {
    return false;
  }
  // Reject the Store shim: it can exit 0 on the probe yet trigger a Store
  // popup (or fail) on the real invocation.
  const execPath = (result.stdout || "").trim();
  return !isWindowsAppsShim(execPath);
}

const interpreter = candidates.find(probe);
if (!interpreter) {
  process.stderr.write(
    "apothem: Python " +
      `${MIN_PYTHON[0]}.${MIN_PYTHON[1]}+` +
      " is required but no suitable interpreter was found.\n" +
      "Install Python from https://www.python.org/downloads/ or point the\n" +
      "APOTHEM_PYTHON environment variable at an interpreter's full path,\n" +
      "then retry. Only full-path PATH entries are searched, never the\n" +
      "current folder.\n",
  );
  process.exit(1);
}

const [command, ...lead] = interpreter;
const env = {
  ...process.env,
  PYTHONSAFEPATH: "1",
  PYTHONPATH: [vendorPath, sourcePath, ...userPythonPath].join(delimiter),
};

const run = spawnSync(command, [...lead, "-c", engineProgram, ...process.argv.slice(2)], {
  stdio: "inherit",
  env,
});

// A spawn-level failure (ENOENT: interpreter vanished between probe and run;
// EPERM: not executable) leaves `run.status` null with the cause in `run.error`
// — report it instead of exiting a bare 1. A signal termination likewise leaves
// `status` null; surface the signal so a killed child is not mistaken for a
// clean exit.
if (run.error) {
  process.stderr.write(
    `apothem: failed to run '${command}': ${run.error.message}\n` +
      "Point APOTHEM_PYTHON at a Python that runs, then retry.\n",
  );
  process.exit(1);
}
if (run.signal) {
  process.stderr.write(`apothem: interpreter terminated by signal ${run.signal}\n`);
  process.exit(1);
}
process.exit(run.status ?? 1);
