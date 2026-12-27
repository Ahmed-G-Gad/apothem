"""Why this module exists — the three shapes the surface scan produces.

Scanning the AI-conventions surfaces yields three results in sequence: what one
surface contains, whether a pair of surfaces agrees on a shared claim, and what
should be authored to close the gap. Each stage reads the previous stage's
shape and none of them needs the others' machinery.

Scope. Pure declaration, no behavior. Holding the shapes here is what keeps the
pipeline acyclic: the scanner produces them and the renderer consumes them, so
both depend on this module and neither depends on the other.
"""

from __future__ import annotations

from dataclasses import dataclass

from apothem.audit.ai_surface_catalog import SurfaceDescriptor
from apothem.audit.ai_surface_parsing import HeadingBlock


@dataclass
class SurfaceScan:
    """What the scan of one instruction file found.

    Attributes:
        descriptor: The catalog entry of the file.
        presence: Whether the file exists.
        sha256: The hash of its content, or None when it is absent.
        line_count: Its number of lines.
        headings: Its headings, each with the text below it.
        section_presence: Section identifier -> present, absent or renamed.
        raw_content: The whole text.
    """

    descriptor: SurfaceDescriptor
    presence: str
    sha256: str | None
    line_count: int
    headings: list[HeadingBlock]
    section_presence: dict[str, str]
    raw_content: str


@dataclass(frozen=True)
class CoherenceVerdict:
    """Whether two files agree on one shared section.

    Attributes:
        section_slug: The section's identifier.
        section_display: Its title.
        verdict: ``coherent``, ``partial``, ``contradicts`` or ``n/a``.
        rationale: What led to the verdict, in a sentence.
    """

    section_slug: str
    section_display: str
    verdict: str
    rationale: str


@dataclass(frozen=True)
class PlanAction:
    """One thing to do to one instruction file.

    Attributes:
        surface: The file, relative to the project root.
        action: The kind of work, such as ``author-from-template``.
        detail: The work in words.
        target_phase_hint: The later step that carries it out.
    """

    surface: str
    action: str
    detail: str
    target_phase_hint: str
