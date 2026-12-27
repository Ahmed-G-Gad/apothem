"""Per-subcommand ``--help`` epilog blocks for the Apothem CLI.

Each block carries Examples, Related commands, and Exit codes. The blocks are
line-structured, so every paragraph is marked with Click's no-rewrap marker
(see :func:`_keep_line_structure` at the end of this module); without it Click
re-flows each list into one run-on paragraph.
"""

from __future__ import annotations

_EP_INSTALL = """
Examples:
  apothem install --harness claude-code
  apothem install --harness all --project .
  apothem install --harness claude-code --dry-run
  apothem install --harness grok-build --profile ~/profile.yaml --json
  apothem install --harness zed --include-absent

Tool detection:
  install writes a harness only when its tool is found on this machine.
  --harness all skips each harness whose tool is not found and names it;
  a named harness whose tool is not found is refused. --include-absent,
  APOTHEM_INCLUDE_ABSENT=1 or install.include_absent in the profile
  installs it anyway; install.assume_present counts a harness as found.

Related commands:
  harnesses detect  Check which tools are on this machine
  installing  Same as install
  update      Re-apply current profile to a harness
  uninstall   Remove a harness configuration
  verify      Check installation status

Exit codes:
  0  Adapter installed successfully (absent tools skipped with --harness all)
  1  Expected validation, profile, harness, project, or adapter error; the
     named harness's tool was not found (harness.tool_absent); or no
     selected tool was found (harness.none_present)
  2  Partial: the run stopped and something it wrote is still there, or a
     file Apothem keeps its block in was left as it is because of its
     Apothem marker lines (fix them as the warning says, then run
     apothem update --harness <name> again)
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_UNINSTALL = """
Examples:
  apothem uninstall --harness claude-code
  apothem uninstall --harness all --project . --yes
  apothem uninstall --harness claude-code --yes

Related commands:
  install      Install a harness configuration
  uninstalling Same as uninstall
  verify       Check installation status

Exit codes:
  0  Adapter uninstalled or was not installed
  1  Harness not found, confirmation declined or unavailable
     (non-interactive or JSON mode without --yes), or every removal failed
     before removing anything
  2  Partial removal or an unfinished uninstall — files were removed before
     a failure, Apothem's files stay behind a link, a file holds two
     different blocks between Apothem's markers or marker lines Apothem
     cannot tell from your text, an earlier release's files differ from this
     release's, or the install has no record (for the last two, first fix
     each file a warning names for an Apothem marker, then run
     apothem update --harness <name>, then uninstall again)
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_ROLLBACK = """
Examples:
  apothem rollback --harness claude-code --last
  apothem rollback --harness claude-code --install-id 01J9Z…  --yes
  apothem rollback --harness grok-build --project . --last --json

Related commands:
  install    Install a harness configuration
  uninstall  Remove a harness configuration
  verify     Check installation status

Exit codes:
  0  Pre-install state restored from the recorded backups
  1  No matching install record, unknown install-id, harness/project error,
     or confirmation declined or unavailable without --yes
  2  Partial restore after at least one backup was restored
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_UPDATE = """
Examples:
  apothem update --harness claude-code
  apothem update --harness all --project .
  apothem update --harness claude-code --dry-run

Tool detection:
  An installed harness is refreshed whether or not its tool is found (a
  note suggests uninstall when it is gone). A harness that is not installed
  yet is treated as install treats it: skipped with --harness all, refused
  when named, unless --include-absent or APOTHEM_INCLUDE_ABSENT=1 is set.

Related commands:
  install   Install a harness configuration
  updating  Same as update
  verify    Check installation status

Exit codes:
  0  Adapter updated successfully
  1  Expected validation, profile, harness, project, or adapter error, or
     the tool of a harness not yet installed was not found
  2  Partial: the run stopped and something it wrote is still there, or a
     file Apothem keeps its block in was left as it is because of its
     Apothem marker lines (fix them as the warning says, then run
     apothem update --harness <name> again)
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_VERIFY = """
Examples:
  apothem verify --harness claude-code
  apothem verify --harness all --project .
  apothem verify --harness claude-code --profile ~/profile.yaml
  apothem verify --harness claude-code --json

Notes:
  Without --profile, verify checks that the files are there and valid.
  With --profile it also fails when they do not match that profile.

Related commands:
  install Install a harness configuration
  update  Re-apply current profile to a harness
  status  Report install/verify/drift across every harness

Exit codes:
  0  The files are in place (with --profile, they also match it)
  1  A file is missing or invalid, or does not match --profile
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_STATUS = """
Examples:
  apothem status
  apothem status --project .
  apothem status --profile ~/profile.yaml
  apothem status --json

Notes:
  --profile selects the drift baseline; without it the default profile
  (~/.config/apothem/profile.yaml) is used.

Related commands:
  verify          Verify a specific harness installation
  diff            Preview pending changes for a harness
  harnesses list  List all registered harnesses

Exit codes:
  0  Status reported (drift is reported, not an error)
  1  Expected validation error (invalid --profile or missing --project path)
  2  At least one adapter failed to report its status
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_DIFF = """
Examples:
  apothem diff --harness claude-code
  apothem diff --harness grok-build --project .
  apothem diff --harness claude-code --json

Related commands:
  status   Report install/verify/drift across every harness
  verify   Verify a specific harness installation
  install  Apply the previewed changes

Exit codes:
  0  Diff reported (pending changes are reported, not an error)
  1  Expected validation, profile, harness, or project error
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_DOCTOR = """
Examples:
  apothem doctor
  apothem doctor --project .
  apothem doctor --json

Checks each installed harness: its verify must pass and every hook command
its install registered that doctor can trust must start (run with a no-op
payload); a hook command it cannot trust, or whose install it finds no
record of, is reported as not checked, with the reason. A harness that is
not installed is reported, not failed. Project-scope harnesses are checked
when --project names their root.

Related commands:
  harnesses list  List all registered harnesses
  verify          Check a specific harness

Exit codes:
  0  All checks passed (also when no harness is installed yet)
  1  An installed harness does not verify, a registered hook command cannot
     start, an install ledger cannot be read, an adapter could not be loaded
     or probed, or the shared profile is present but failed schema validation
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_PROFILE_SHOW = """
Examples:
  apothem profile show
  apothem profile show --json

Related commands:
  profile init  Create a schema-valid shared profile
  profile set   Set a key in the shared profile
  profile edit  Open the profile in the system editor

Exit codes:
  0  Success
  1  Profile missing or invalid
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_PROFILE_INIT = """
Examples:
  apothem profile init
  apothem profile init --profile ./profile.yaml --force

Related commands:
  profile show  Display the shared profile
  profile edit  Open the profile in the system editor

Exit codes:
  0  Profile scaffold created
  1  Profile exists or cannot be written
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_PROFILE_SET = """
Examples:
  apothem profile set identity.name "Ada Lovelace"
  apothem profile set preferences.style concise
  apothem profile set seriousness SHARED
  apothem profile set enforcement.sprints true
  apothem profile set orchestration.limits.pause_at_usage_percent 85
  apothem profile set orchestration.max_parallel_agents null
  apothem profile set review.round_cap 4

Where the field may be empty, null and ~ clear it. Quote a VALUE that holds
spaces, [...] or {...} for your shell.

Related commands:
  profile show  Display the shared profile
  profile edit  Open the profile in the system editor

Exit codes:
  0  Key set successfully
  1  Invalid key, value, or unwritable profile (profile unchanged)
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_PROFILE_INSTRUCTIONS = """
Examples:
  apothem profile instructions
  apothem profile instructions --from my-instructions.md
  pbpaste | apothem profile instructions --from -
  apothem profile instructions --json

The report names the command that updates each tool with an old copy. Apothem
writes the text only to files in your home directory: a file inside a project
never gets it, only a line that says where your file is. Each tool sends it to its
model. In the profile, instructions.only_for gives a
section to some tools alone, and instructions.file names another file.

Related commands:
  update        Carry the saved text into an installed tool
  profile show  Display the shared profile

Exit codes:
  0  Text saved, or report shown
  1  The text cannot be used, or the profile is missing or invalid
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_LEARNING_REVIEW = """
Examples:
  apothem learning review
  apothem learning review --project path/to/project --json

Reads the signals the hooks captured in the project's workspace while
enforcement.learning_loop is on, rewrites learning/lessons/<agent>.md, and
writes a draft under learning/skills/ for each lesson that reaches
memory.lesson_promote_confidence. Nothing is installed.

Exit codes:
  0  Review finished, or the learning loop is off
  1  Invalid profile, missing project, or a signal store that cannot be read
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_ROUTING_EVALUATE = """
Examples:
  apothem routing evaluate ~/.claude/projects/my-project/session.jsonl
  apothem routing evaluate ~/.claude/projects/my-project --baseline balanced
  apothem routing evaluate session.jsonl --tier fast=<model id> --tier deep=<model id>

Reads the usage records in each transcript, maps each model to a tier with the
profile's orchestration.routing.tiers (or --tier), and prices the tokens with
orchestration.routing.relative_cost. The baseline prices the same tokens as if
all ran on one tier. Costs are relative, not money; all token kinds count
equally. A model no tier names is priced at the baseline in both columns.

Exit codes:
  0  Report written
  1  No transcript found, an invalid --tier, or an invalid profile
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_PROFILE_EDIT = """
Examples:
  apothem profile edit

Related commands:
  profile show  Display the shared profile
  profile set   Set a key in the shared profile

Exit codes:
  0  Editor exited normally
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_HARNESSES_LIST = """
Examples:
  apothem harnesses list
  apothem harnesses list --json

Related commands:
  harnesses show  Show details for a specific harness
  doctor          Run system diagnostics

Exit codes:
  0  Success
  1  Every adapter failed to load or report
  2  At least one adapter listed, at least one failed
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_HARNESSES_DETECT = """
Examples:
  apothem harnesses detect
  apothem harnesses detect --harness claude-code
  apothem harnesses detect --harness zed --json

Looks for each tool's executable on PATH, then its configuration folder,
without starting it. An installer script can run it before install. With
APOTHEM_INCLUDE_ABSENT=1, install skips no harness, so the exit code is 0
whatever is found.

Related commands:
  harnesses list  List all registered harnesses
  install         Install a harness configuration

Exit codes:
  0  The named tool was found (with all or no --harness: at least one was),
     or APOTHEM_INCLUDE_ABSENT is on
  1  The tool was not found
  64 Usage error: unknown harness name, option or command, or a missing or
     invalid value
"""

_EP_HARNESSES_SHOW = """
Examples:
  apothem harnesses show claude-code
  apothem harnesses show claude-code --json

Related commands:
  harnesses list  List all registered harnesses

Exit codes:
  0  Success
  1  Harness not found
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_BACKUPS_PRUNE = """
Examples:
  apothem backups prune
  apothem backups prune --keep 3 --dry-run
  apothem backups prune --harness claude-code --keep 1 --json

Related commands:
  rollback   Restore a harness to the state before its recorded install
  uninstall  Remove a harness configuration

Exit codes:
  0  Pruned, or nothing to prune
  1  Unknown harness, or nothing could be pruned (the install records could not
     be read, or a backup set could not be removed)
  2  Partial prune: at least one harness pruned before a failure
  64 Usage error: unknown option or command, or a missing or invalid value
     (including --keep below 1)
"""

_EP_COMPLETION = """
Examples:
  apothem completion bash >> ~/.bashrc
  apothem completion zsh  >> ~/.zshrc
  apothem completion fish > ~/.config/fish/completions/apothem.fish
  apothem completion powershell >> $PROFILE

Enabling completion is opt-in — this command only prints the script; it never
edits your shell startup files. Append the output to the file shown above (or
source it ad-hoc), then restart the shell.

Exit codes:
  0  Completion script emitted
  64 Unsupported shell requested, or another usage error
"""

_EP_QUICKSTART = """
Examples:
  apothem quickstart
  apothem quickstart --harness claude-code --yes
  apothem quickstart --harness all --project . --yes
  apothem quickstart --harness claude-code --json

Without --harness, quickstart asks which harness to install; a run that
cannot ask (--yes, --json, or no terminal) must name one. The question
lists the tools found on this machine first. 'all' installs every supported
harness whose tool is found and is never the default; a named harness whose
tool is not found is refused unless --include-absent is passed.

Related commands:
  install   Install a harness from the shared profile
  verify    Confirm an installation is live
  doctor    Check environment + installation health

Exit codes:
  0  Guided run completed
  1  Expected validation, profile, harness, project, or adapter error, or
     the tool was not found (harness.tool_absent, harness.none_present)
  2  Partial: the run stopped and something it wrote is still there, or a
     file Apothem keeps its block in was left as it is because of its
     Apothem marker lines (fix them as the warning says, then run
     apothem update --harness <name> again)
  64 Usage error: unknown option or command, or a missing or invalid value
"""

_EP_MIGRATE_WORKSPACE = """
Examples:
  apothem migrate-workspace
  apothem migrate-workspace --project .
  apothem migrate-workspace --dry-run --json
  apothem migrate-workspace --adopt --dry-run

The records come from .apothem/<harness>/ and go to .apothem/memory/,
.apothem/contexts/ and .apothem/learning/. A record two harnesses both hold is
kept once.

--adopt also copies unfinished work (loose plan, spec and notes files, and the
harness memories kept for this project) into .apothem/adopted/<date>/ with a
REPORT.md. Sources are kept unless --move is given and confirmed. Running it
again skips content adopted on any earlier date. In a git repository it copies
nothing until .gitignore covers .apothem/adopted/.

Related commands:
  install   Install a harness from the shared profile
  status    Report installed harnesses + drift

Exit codes:
  0  The move is done, or there was no older layout to move
  1  The folder cannot be used, or --adopt was refused
  2  With --adopt: some files could not be copied or removed
  64 Usage error: unknown option or command, or a missing or invalid value
"""


def _keep_line_structure(epilog: str) -> str:
    """Prefix every paragraph of *epilog* with Click's no-rewrap marker.

    Click re-wraps help text paragraph by paragraph; a paragraph whose first
    line is ``\\b`` is printed with its line breaks and indentation intact.
    """
    paragraphs = epilog.strip("\n").split("\n\n")
    return "\n" + "\n\n".join(f"\b\n{paragraph}" for paragraph in paragraphs) + "\n"


# Mark every epilog defined above, so a new _EP_* block cannot forget it.
for _name, _value in list(globals().items()):
    if _name.startswith("_EP_") and isinstance(_value, str):
        globals()[_name] = _keep_line_structure(_value)
