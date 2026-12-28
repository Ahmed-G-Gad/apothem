"""The command and skill names each harness already uses for its own features.

No Apothem command or skill may take a name a harness uses for one of its own
slash commands, bundled skills or bundled workflows: a harness that lets a
user or project skill win over its built-in would lose that feature, and one
that keeps its built-in would hide Apothem's copy. Every install path that
writes a command or skill under its bare name leaves out a name in this set
(see :func:`reserved_names`). Namespaced forms, such as the Claude Code
plugin's ``/apothem:<name>``, never take the bare name and are not affected.

Each set holds the names as the harness's slash menu shows them, without the
leading ``/``, aliases included. Each name is one a vendor documentation page
named beside its set lists. The Cline, DeepSeek Harness and Muse Code pages
were first read on 2026-12-21, and every other harness's pages on 2026-12-19
(:data:`RETRIEVED`); an entry names the later date its pages were read again. A
vendor's own changelog counts as its page, and so does the list a run of the
tool prints. A name that only a source file, an issue tracker, a third-party
page or a search summary reported is not listed. Names are compared exactly: an
install never treats one as a pattern (see
:func:`apothem.harnesses._shared.install_driver_types.literal_glob`).
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

from apothem.lib.propagation import InstallEntry, load_manifest

#: The date the lists below were read from their vendor pages, except the
#: Cline, DeepSeek Harness and Muse Code lists, first read 2026-12-21; a
#: "re-read" comment beside a list (Grok Build's names 2026-12-21) names a
#: later read of its pages.
RETRIEVED: Final[str] = "2026-12-19"

#: Install sources whose members are written under their bare names: each
#: command file becomes ``<name>`` and each skill folder keeps its name.
NAMED_SOURCES: Final[frozenset[str]] = frozenset({"commands", "skills"})


def _names(text: str) -> frozenset[str]:
    """Return the whitespace-separated names in *text* as a frozen set."""
    return frozenset(text.split())


_BUILTIN_NAMES: dict[str, frozenset[str]] = {
    # https://antigravity.google/docs/slash-commands
    # https://antigravity.google/docs/commands/antigravity-guide/
    # https://antigravity.google/docs/cheatsheet/
    "antigravity": _names(
        """
        plan grill-me goal swarm automation run-workflow browser schedule
        teamwork boost btw codesearch voice generative_ui antigravity-guide diff
        compact context resume agents learn agy-customizations
        mcp-app-development plugin theme permissions effort statusline title
        usage credits changelog
        """
    ),
    # https://code.claude.com/docs/en/commands (re-read 2026-12-22)
    # https://code.claude.com/docs/en/skills
    # https://code.claude.com/docs/en/workflows
    "claude_code": _names(
        """
        access add-dir advisor agents allowed-tools android app
        artifact-capabilities artifact-diagramming artifacts auto-mode-setup
        autocompact autofix-pr background bashes batch bg big-bets branch btw
        buddy bug cd changelog checkpoint checkup chrome claude-api
        claude-approvals claude-in-chrome clear code-review color compact config
        context continue copy
        cost dataviz debug deep-research design design-login design-sync
        desktop diff doctor effort eval-builder exit export fast feedback
        fewer-permission-prompts focus fork goal heapdump help hooks ide import
        init insights install-github-app install-slack-app ios keybindings
        list-agents login logout loop mcp memory mobile model motion new
        notifications output-style passes peers permissions plan plugin
        plugin-authoring powerup pr-comments privacy-settings proactive project
        quit radio rate-limit-options rc recap release-notes reload-plugins
        reload-skills remote-control remote-env rename reset restart resume review
        rewind routines run run-skill-generator sandbox schedule scroll-speed
        security-review settings setup-bedrock setup-vertex share ship ship-local
        simplify skill-doctor skills slides stats status statusline steward
        stickers stop subtask tags tasks team-onboarding teleport
        terminal-setup theme tp tui ultraplan ultrareview undo update
        update-config upgrade usage usage-credits verify vim voice web-setup whiteboard
        workflow-authoring workflows
        """
    ),
    # https://docs.cline.bot/core-workflows/using-commands.md
    # https://docs.cline.bot/usage/tui.md (both read 2026-12-21)
    # The terminal menu of Cline CLI 3.0.77 (read 2026-12-27; config, theme,
    # plugins, skills, fork and team)
    "cline": _names(
        """
        newtask smol compact newrule deep-planning reportbug settings model
        account mcp undo clear history help quit config theme plugins skills
        fork team
        """
    ),
    # https://www.codebuddy.ai/docs/cli/slash-commands
    # https://www.codebuddy.ai/docs/cli/skills
    "codebuddy": _names(
        """
        help clear new login logout doctor status add-dir agents multitask
        branch fork btw compact config context context-window cost init mcp
        memory model model:lite model:reasoning tool-mode agent-mode
        model:image-gen model:video-gen permissions plan goal upgrade bashes
        terminal-setup todos statusline security-review theme export feedback
        resume rewind sandbox stats ide plugin plugin-validate reload-plugins
        skills insights simplify code-review verify copy debug
        """
    ),
    # https://learn.chatgpt.com/docs/reference/slash-commands (re-read
    # 2026-12-20; developers.openai.com/codex pages redirect there)
    # https://learn.chatgpt.com/docs/build-skills.md (the bundled skills)
    # https://learn.chatgpt.com/docs/developer-commands?surface=cli (the Codex
    # CLI's built-in slash commands; read 2026-12-27)
    # The system skills Codex CLI 0.180.0 installs (seen 2026-12-27)
    "codex": _names(
        """
        agents app approve apps archive btw cd chat clear cloud
        cloud-environment compact config copy cwd daemon daybreak debug-config
        delete diff exit experimental export fast feedback fork goal hooks ide
        ide-context import init keymap local logout mcp memories mention model
        new permissions persistent pet pets pin plan plugins presets project ps
        pwd quit raw reasoning recap rename resume review
        setup-default-sandbox side skills status statusline stop subagents theme
        title tui usage vim voice warnings worktree skill-creator skill-installer
        clean create-statusline imagegen openai-docs review-agent
        """
    ),
    # https://docs.grok.com/build/modes-and-commands (the terminal app's
    # commands; goal, flush, memory, mem and dream are marked shell-provided
    # there; re-read 2026-12-21)
    # https://docs.grok.com/build/agents-window/skills (the desktop app's
    # built-in skills; re-read 2026-12-21)
    "grok_build": _names(
        """
        quit exit help home new clear resume sessions fork rename title share
        session-info context compact rewind export copy find transcript model
        m effort always-approve auto-review plan view-plan btw loop imagine
        imagine-video tasks create-workflow workflow workflows deep-research
        queue dashboard settings config theme t compact-mode multiline ml
        vim-mode timestamps density terminal-setup config-agents agents
        personas remember import-claude resume-claude resume-codex feedback
        release-notes changelog usage privacy login logout hooks plugins
        marketplace skills mcps connectors goal flush memory mem dream
        automate autopilot canvas create-hook create-rule create-skill
        create-subagent cursor-blame migrate-to-skills review review-bugbot
        review-security sdk shell split-to-prs update-cursor-settings
        """
    ),
    # The command package READMEs of DeepSeek Harness at the pinned tag
    # dsh-v0.4.0-rc.1 (read 2026-12-28), under
    # https://github.com/deepseek-ai/deepseek-harness/tree/dsh-v0.4.0-rc.1/packages/
    # compaction/command-compact, feedback/command-feedback, goal/command-goal,
    # plan/plan-mode, session-query/session-log-export,
    # interaction/permission-presets and experimental/timeline, and the
    # bundled skills of skill/skill-office (office) and
    # experimental/skill-badge (dsh-badge). Command aliases appear only in the
    # source file interaction/commands/src/builtin.ts, so none is listed.
    # The Web app's own commands model, file and side and the dsh-doc skill come
    # from the READMEs of their packages, such as client/ui-model-selection.
    "deepseek_harness": _names(
        """
        compact export feedback goal permission plan timeline office dsh-badge
        model file side dsh-doc
        """
    ),
    # https://geminicli.com/docs/reference/commands/ (re-read 2026-12-20)
    "gemini_cli": _names(
        """
        about agents auth bug chat clear commands compress copy directory dir
        docs editor extensions help ? hooks ide init mcp memory model
        permissions plan policies privacy quit exit restore resume rewind
        settings shells bashes setup-github skills stats terminal-setup theme
        tools upgrade vim
        """
    ),
    # VS Code chat:
    # https://code.visualstudio.com/docs/agents/reference/ai-features-cheat-sheet
    # https://code.visualstudio.com/docs/copilot/reference/copilot-vscode-features
    # Copilot CLI:
    # https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference
    # (its command table re-read 2026-12-22)
    # https://github.com/github/copilot-cli/blob/main/changelog.md (read
    # 2026-12-22, for remove-dir, computer, loop and memory, which the command
    # table does not list; /help of Copilot CLI 1.0.129, read 2026-12-27, for
    # ahp, environments and index)
    "github_copilot": _names(
        """
        plan compact clear fork automate init agents mcp skills plugin yolo
        add-dir remove-dir after agent app ask btw allow-all autopilot goal changelog
        release-notes chronicle new reset clikit collect-debug-logs computer context
        copy cwd cd delegate diagnose diff downgrade env every exit quit
        extensions extension experimental feedback bug fleet help ide
        instructions keep-alive caffeinate limits list-dirs login logout loop lsp
        memory model models permissions pr refine remote rename research
        reset-allowed-tools restart resume continue review rubber-duck sandbox
        search find security-review session sessions settings config share
        export statusline footer streamer-mode on-air subagents tasks
        terminal-setup theme tuikit undo rewind update upgrade usage user
        version vim voice workflows branch worktree move ahp environments index
        """
    ),
    # https://docs.z.ai/devpack/tool/zcode lists no slash commands, so no
    # name is listed. The GLM install configures GLM as a model backend and
    # writes no command or skill, so the empty set costs nothing.
    "glm": frozenset(),
    # https://hermesagent.com/docs/reference/slash-commands
    # https://hermesagent.com/docs/reference/skills-catalog
    "hermes": _names(
        """
        new reset clear history save prompt compose retry undo rewind title
        compress rollback diff backup stop pause discard queue q steer goal
        loop refine review moa resume redraw status context ctx agents tasks bg
        btw branch fork worktree handoff journey learning memory-graph config
        model personality verbose fast reasoning skin statusbar sb voice yolo
        approvals footer busy autoprune timestamps wake tools mcp toolsets
        browser skills memory bundles learn plan init cron suggestions suggest
        blueprint bp curator kanban connectors reload plugins pet help palette
        version whoami usage billing login insights update platforms paste copy
        image debug profile quit exit start sethome topic mute approve deny
        restart apple-notes apple-reminders findmy imessage claude-code codex
        computer-use hermes-agent architecture-diagram ascii-video
        baoyu-infographic claude-design humanizer manim-video p5js
        popular-web-designs songwriting-and-ai-music sdlc-review
        email-inbox-triage himalaya youtube-content obsidian
        document-to-action-items maps meeting-action-items microsoft-office pdf
        product-price-monitor teams-meeting-pipeline weekly-review-planning
        arxiv competitor-news-monitor grounded-citations xurl
        codebase-inspection dogfood github requesting-code-review
        simplify-code spike systematic-debugging test-driven-development
        blocked-page-recovery
        """
    ),
    # https://www.kimi.com/code/docs/en/kimi-code-cli/reference/slash-commands.html
    # https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html
    "kimi_code": _names(
        """
        login logout workspace provider model secondary-model subagent-model
        settings config lab experiments experimental permission editor theme
        new clear sessions resume worktree tasks task fork title rename compact
        undo reload reload-tui init export-md export export-debug-zip
        import-sessions copy find add-dir web desktop install-desktop yolo yes
        auto plan swarm tower goal help h ? btw usage status mcp plugins
        version feedback bug exit quit q mcp-config custom-theme update-config
        check-kimi-code-docs import-from-cc-codex sub-skill
        """
    ),
    # https://kiro.dev/docs/reference/slash-commands/
    # https://kiro.dev/docs/ide/chat/slash-commands/
    "kiro": _names(
        """
        help quit exit q clear recap context model agent upgrade-agent spawn
        chat fullscreen sessions session-id save load editor reply checkpoint
        plan spec guide knowledge compact paste tools permissions prompts hooks
        usage mcp config powers theme kmux title copy diagram transcript code
        experiment tangent todos issue logdump settings autonomous sandbox
        effort workflow goal rewind review changelog architecture-selection
        quick-spec bug-fix context-gatherer general-task-execution workflow-run
        """
    ),
    # https://dev.meta.ai/docs/muse-code/interactive (the slash commands and the
    # built-in plan skill), https://dev.meta.ai/docs/muse-code (login),
    # https://dev.meta.ai/docs/muse-code/agents (models),
    # https://dev.meta.ai/docs/muse-code/extending (grill, taste, threejs,
    # migrate), https://dev.meta.ai/docs/cookbook/muse-code (grilling,
    # grill-with-docs) and https://dev.meta.ai/docs/muse-code/changelog, all
    # read 2026-12-21. The changelog names the commands context (1.4.28),
    # plugins (1.4.24), hud, status and cron (1.4.15), model, usage, exit and
    # logout (1.4.23), and feedback, bug, rules, mcp and theme (1.4.14 and
    # 1.4.15), and the bundled skills git and test-writing (1.4.23), web3d
    # (1.4.24), browser-game (1.4.15) and gamedev (1.5.0). The last five lines
    # are the /help list and the bundled skills of Muse Code 1.5.5 (read
    # 2026-12-27).
    "muse_code": _names(
        """
        help keymap new clear name resume fork rewind side btw compact recap
        export copy goal loop tasks subagents stop workflows voice settings
        effort login models plan grill taste threejs migrate grilling
        grill-with-docs gamedev context plugins hud status cron model usage
        exit logout feedback bug rules mcp theme git test-writing web3d
        browser-game
        init permissions skills import quit vim upgrade onboarding
        deep-research doctor create-plugin create-skill manage-settings
        resume-claude resume-codex computer-use blender read-session python-env
        table-fit visual-coding workflow-authoring requirements-clarification
        greenfield-project-scaffolding browser-app-delivery
        durable-test-collateral game-3d-visuals 3d-asset-generation
        """
    ),
    # https://docs.openclaw.ai/tools/slash-commands
    # https://docs.openclaw.ai/tools/skills
    "open_claw": _names(
        """
        new reset name fork compact stop session export-session export
        export-trajectory trajectory think thinking t verbose v trace fast
        reasoning reason elevated elev exec login model default models queue
        followup steer tell help commands tools status goal dashboard
        diagnostics openclaw context whoami id usage skill learn loop allowlist
        approve btw side subagents acp agents config mcp plugins plugin debug
        restart update send tts activation bash pair voice talkvoice codex card
        bot-ping bot-version bot-help bot-upgrade bot-logs coding-agent
        skill-creator
        """
    ),
    # https://opencode.ai/docs/cli/tui/ (re-read 2026-12-22). The commands page
    # (https://opencode.ai/docs/commands/) lists no built-in name; it says a
    # custom command can replace a built-in one. The command list of OpenCode
    # 2.6.7 and its changelog (read 2026-12-27) add goal, init, review and
    # automation.
    "opencode": _names(
        """
        new sessions models agents undo redo editor highlights btw goal init
        review automation
        """
    ),
    # https://qwenlm.github.io/qwen-code-docs/en/users/features/commands/
    # (re-read 2026-12-20, and 2026-12-22 for btw; it names the bundled skills
    # review, coordinate, loop, goal-draft, autofix-pr, simplify and qc-helper
    # too)
    "qwen_code": _names(
        """
        init summary compress summarize compress-fast resume continue recap
        restore delete branch btw fork rewind rollback export rename tag commit pr
        clear reset new context history diff log theme vim voice directory dir
        cd editor statusline terminal-setup language mcp import-config tools
        skills learn curator plan approval-mode peers model effort output-style
        extensions memory remember forget dream hooks reload-plugins
        permissions agents arena goal tasks workflows lsp trust advisor help ?
        status about stats usage settings config auth connect login logout
        upgrade doctor docs ide insight setup-github bug copy quit exit review
        coordinate loop goal-draft autofix-pr simplify qc-helper
        """
    ),
    # https://docs.trae.ai/ide/slash-commands
    # https://docs.trae.ai/ide/skills
    # https://docs.trae.cn/ide_built-in-workflows and the TRAE CN skills page
    # (read 2026-12-27; goal and TRAE-security-review)
    "trae": _names(
        """
        plan spec goal TRAE-generate-mini-app TRAE-debugger TRAE-code-review
        TRAE-security-review
        """
    ),
    # https://docs.devin.ai/desktop/cascade/workflows
    # https://docs.devin.ai/desktop/cascade/skills
    # https://docs.devin.ai/cli/reference/commands
    # https://docs.devin.ai/cli/changelog/stable.md (read 2026-12-27; share,
    # goal and mouse)
    "windsurf": _names(
        """
        plan mode normal code accept-edits smart ask bypass yolo dangerous
        autonomous model fast theme fusion clear new continue fork steps revert
        resume ls list-sessions rename title rename-session recap rm-session
        export exit quit workspace workspaces add-dir undo-add-dir remove-dir
        btw hooks mcp help shortcuts config bug update upgrade login logout
        login-status status org copy feedback vim context usage session-stats
        stats compact confetti cloud handoff repo platform open ssh pickup
        archive share goal mouse
        """
    ),
    # https://zed.dev/docs/ai/agent-panel
    # https://zed.dev/docs/ai/skills
    "zed": _names("compact create-skill"),
}

#: Harness registry key -> the names that harness uses for its own features.
BUILTIN_NAMES: Final[Mapping[str, frozenset[str]]] = MappingProxyType(_BUILTIN_NAMES)


def builtin_names(harness: str) -> frozenset[str]:
    """Return the names *harness* uses for its own features (empty when unknown)."""
    return BUILTIN_NAMES.get(harness, frozenset())


def writes_bare_names(entry: InstallEntry) -> bool:
    """Return True when *entry* writes commands or skills under their bare names."""
    return entry.source.rstrip("/") in NAMED_SOURCES


def reserved_names(harness: str, entry: InstallEntry) -> frozenset[str]:
    """Return the names *entry* must leave out when *harness* installs it.

    An entry that writes no commands or skills reserves nothing. A folder in
    the user home is read by every harness that installs into it, and every
    one of those installs writes the same folders, so it leaves out the names
    of all of them. Any other entry leaves out *harness*'s own names.

    Args:
        harness: The registry id of the harness that installs.
        entry: The manifest entry being installed.

    Returns:
        The skill and command names to leave out; empty when none are reserved.
    """
    if not writes_bare_names(entry):
        return frozenset()
    if not entry.user_level:
        return builtin_names(harness)
    target = entry.target.rstrip("/")
    names: set[str] = set(builtin_names(harness))
    for name, rules in load_manifest().items():
        if any(
            other.user_level
            and writes_bare_names(other)
            and other.target.rstrip("/") == target
            for other in rules.install
        ):
            names |= builtin_names(name)
    return frozenset(names)


__all__ = [
    "BUILTIN_NAMES",
    "NAMED_SOURCES",
    "RETRIEVED",
    "builtin_names",
    "reserved_names",
    "writes_bare_names",
]
