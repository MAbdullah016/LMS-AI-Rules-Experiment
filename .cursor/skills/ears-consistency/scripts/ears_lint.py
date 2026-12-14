#!/usr/bin/env python3
"""Mechanical checks for docs/screens EARS specs. See ../SKILL.md."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

REQ_HEADING = re.compile(r"^## Requirements\s*$", re.MULTILINE)
SECTION_HEADING = re.compile(r"^### (Ubiquitous|Event-driven|State-driven|Unwanted|Cross-screen)\s*$")
# Ref segment may include hyphens (e.g. R-S-05-48, R-T05-01, R-S04b-11)
_EARS_ID_CORE = r"R-(?:[A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*-\d+)"
EARS_ID = re.compile(rf"\*\*({_EARS_ID_CORE})\*\*")
REF_META = re.compile(r"\|\s*\*\*Ref\*\*\s*\|\s*([^|]+)\s*\|")
ALL_R_IDS = re.compile(rf"\b({_EARS_ID_CORE})\b")
SHALL_IN_PROSE = re.compile(
    r"\b(SHALL NOT|SHALL|WHEN|WHILE)\b",
    re.IGNORECASE,
)
PREREQ_LINE = re.compile(
    r"^\*\*Prerequisite:\*\*\s*\[([A-Za-z0-9-]+)\]\(\./([^)]+)\.md\)",
    re.MULTILINE,
)
def ref_to_ears_prefix(ref: str) -> str:
    ref = ref.strip()
    # T-05 → T05, S-04b → S04b. Only the first hyphen is structural.
    parts = ref.split("-", 1)
    if len(parts) == 2:
        return parts[0] + parts[1]
    return ref.replace("-", "")


def split_from_ref(text: str) -> str | None:
    """Parent ref on a piece spec: `Split from: A-01b — path`."""
    match = re.search(r"^Split from:\s*(\S+)", text, re.MULTILINE)
    return match.group(1).strip() if match else None


def is_created_split_parent(text: str) -> bool:
    """Parent that was split into pieces and intentionally has no Code shape."""
    split = major_section(text, "Split")
    if not split or split_from_ref(split):
        return False
    return bool(re.search(r"^Status:\s*Created\s*$", split, re.MULTILINE))


def normalize_ears_id(rid: str) -> str:
    """Collapse hyphens in the ref segment so R-T04-20 matches R-T04-20."""
    m = re.match(r"^(R-.+)-(\d+)$", rid)
    if not m:
        return rid
    prefix = m.group(1)[2:].replace("-", "")
    return f"R-{prefix}-{m.group(2)}"


def ears_id_prefix(rid: str) -> str:
    """Normalized ref segment without number: R-T05-01 → T05."""
    return normalize_ears_id(rid).rsplit("-", 1)[0][2:]


def find_screens_root(start: Path) -> Path | None:
    for parent in [start, *start.parents]:
        candidate = parent / "docs" / "screens"
        if candidate.is_dir():
            return candidate
    return None


def find_spec_for_prefix(screens_root: Path, prefix: str) -> Path | None:
    for md in sorted(screens_root.rglob("*.md")):
        if md.name.startswith("_"):
            continue
        text = md.read_text(encoding="utf-8")
        ref = parse_metadata_ref(text)
        if ref and ref_to_ears_prefix(ref) == prefix:
            return md.resolve()
    return None


def discover_peer_specs(path: Path, screens_root: Path | None) -> list[Path]:
    if screens_root is None:
        return []
    text = path.read_text(encoding="utf-8")
    ref = parse_metadata_ref(text)
    own = ref_to_ears_prefix(ref) if ref else None
    prefixes: set[str] = set()
    for m in ALL_R_IDS.finditer(text):
        pfx = ears_id_prefix(m.group(1))
        if own and pfx == own:
            continue
        prefixes.add(pfx)
    peers: list[Path] = []
    for pfx in sorted(prefixes):
        spec = find_spec_for_prefix(screens_root, pfx)
        if spec and spec.resolve() != path.resolve():
            peers.append(spec)
    return peers


def load_external_catalog(paths: Iterable[Path]) -> tuple[set[str], dict[str, str]]:
    external_defined: set[str] = set()
    external_by_norm: dict[str, str] = {}
    for lp in paths:
        if not lp.is_file():
            continue
        ext_text = lp.read_text(encoding="utf-8")
        _, _, ext_sections = split_requirements_and_rest(ext_text)
        for body in ext_sections.values():
            for m in EARS_ID.finditer(body):
                rid = m.group(1)
                external_defined.add(rid)
                external_by_norm[normalize_ears_id(rid)] = rid
    return external_defined, external_by_norm


def split_requirements_and_rest(text: str) -> tuple[str, str, dict[str, str]]:
    m = REQ_HEADING.search(text)
    if not m:
        return "", text, {}
    start = m.end()
    next_major = re.search(r"\n## (?!#)", text[start:])
    req_block = text[start : start + next_major.start()] if next_major else text[start:]
    rest = text[start + len(req_block) :] if next_major else ""

    sections: dict[str, str] = {}
    current = "_preamble"
    buf: list[str] = []
    for line in req_block.splitlines():
        sm = SECTION_HEADING.match(line)
        if sm:
            if buf:
                sections[current] = "\n".join(buf)
            current = sm.group(1)
            buf = []
        else:
            buf.append(line)
    if buf:
        sections[current] = "\n".join(buf)
    return req_block, rest, sections


def parse_metadata_ref(text: str) -> str | None:
    m = REF_META.search(text)
    return m.group(1).strip() if m else None


def major_section(text: str, title: str) -> str | None:
    match = re.search(rf"^## {re.escape(title)}\s*$", text, re.MULTILINE)
    if not match:
        return None
    rest = text[match.end() :]
    nxt = re.search(r"^## ", rest, re.MULTILINE)
    return rest[: nxt.start()] if nxt else rest


def json_body_in_section(section: str) -> bool:
    """True when a fenced block is JSON or an unlabeled brace/bracket body."""
    lines = section.splitlines()
    index = 0
    while index < len(lines):
        opener = re.match(r"^(```+|~~~+)(.*)$", lines[index].strip())
        if not opener:
            index += 1
            continue
        mark = opener.group(1)[0]
        info = opener.group(2).strip().lower()
        index += 1
        body: list[str] = []
        while index < len(lines):
            close = re.match(rf"^({re.escape(mark)}+)\s*$", lines[index].strip())
            if close and len(close.group(1)) >= len(opener.group(1)):
                break
            body.append(lines[index])
            index += 1
        if info == "json":
            return True
        if info in ("", "text") and "\n".join(body).strip()[:1] in "{[":
            return True
        index += 1
    return False


def lint_code_shape(shape: str, findings: list[tuple[str, str, str]]) -> None:
    if not re.search(r"\bpackage\b", shape, re.IGNORECASE):
        findings.append(
            (
                "error",
                "CODE_SHAPE_PACKAGE",
                "## Code shape does not name a package",
            )
        )
    for lead in ("What this locks", "What stays free"):
        if lead not in shape:
            findings.append(
                (
                    "error",
                    "CODE_SHAPE_LOCK",
                    f"## Code shape missing “{lead}”",
                )
            )
    if not re.search(r"^Verify\b", shape, re.MULTILINE):
        findings.append(
            (
                "error",
                "CODE_SHAPE_VERIFY",
                "## Code shape missing a Verify line",
            )
        )
    for line in shape.splitlines():
        if "Verify" in line:
            continue
        if re.search(
            r"(?:packages|apps)/|\b[\w.-]+/[\w./-]+\.(?:ts|tsx|js|jsx|kt|swift|py)\b",
            line,
        ):
            findings.append(
                (
                    "warning",
                    "CODE_SHAPE_PATH",
                    "## Code shape names a source path; members only, test files on the Verify line: "
                    + line.strip()[:100],
                )
            )


def lint_legacy_fit(fit: str, findings: list[tuple[str, str, str]]) -> None:
    missing: list[str] = []
    for label in ("In", "Read", "Write", "Not here"):
        if not re.search(rf"\*\*{re.escape(label)}:?\*\*", fit):
            missing.append(label)
    if not re.search(r"^[ \t]*(```+|~~~+)\s*mermaid\s*$", fit, re.MULTILINE):
        missing.append("mermaid flowchart")
    if missing:
        findings.append(("error", "FIT_SHAPE", "## Fit missing: " + ", ".join(missing)))
    if re.search(
        r"\b(shared-types|api-client|mock-data)\b|(?:packages|apps)/"
        r"|\b[\w./-]+\.(?:ts|tsx|js|jsx|kt|swift|py)\b",
        fit,
    ):
        findings.append(
            (
                "warning",
                "FIT_IMPLEMENTATION",
                "## Fit names a layer role or a file path; Fit is the product picture",
            )
        )


def lint_fit_and_api(text: str, findings: list[tuple[str, str, str]]) -> None:
    shape = major_section(text, "Code shape")
    fit = major_section(text, "Fit")
    if shape is None and fit is None:
        if not is_created_split_parent(text):
            findings.append(
                (
                    "error",
                    "MISSING_CODE_SHAPE",
                    "Missing ## Code shape (packages and contracts). A legacy ## Fit also satisfies this check.",
                )
            )
    elif shape is not None:
        lint_code_shape(shape, findings)
        if fit is not None:
            findings.append(
                (
                    "warning",
                    "FIT_LEFTOVER",
                    "## Fit is leftover; its facts belong in ## Summary and ## Code shape",
                )
            )
        for title in ("Metadata", "Summary", "Layout", "Navigation", "API contracts"):
            if major_section(text, title) is None:
                findings.append(("error", "MISSING_SECTION", f"Missing ## {title}"))
    else:
        lint_legacy_fit(fit or "", findings)

    api = major_section(text, "API contracts")
    read = re.search(r"\*\*Read:?\*\*\s*(.+)", fit) if fit is not None and shape is None else None
    read_value = read.group(1).strip() if read else ""
    read_is_none = bool(re.match(r"none\b", read_value, re.IGNORECASE)) and not re.search(
        r"\b(GET|POST|PUT|PATCH|DELETE)\b", read_value, re.IGNORECASE
    )
    if read_is_none and api is not None and re.search(r"\bGET\b", api):
        findings.append(
            (
                "error",
                "READ_NONE_GET",
                "## Fit Read is none, but ## API contracts lists a GET",
            )
        )
    if (
        api is not None
        and re.search(r"no provider HTTP", api, re.IGNORECASE)
        and re.search(r"\bGET\b", api)
    ):
        findings.append(
            (
                "error",
                "NO_HTTP_GET",
                "## API contracts says no provider HTTP but lists a GET",
            )
        )
    if api is not None and json_body_in_section(api):
        findings.append(
            (
                "error",
                "JSON_IN_API",
                "## API contracts contains a JSON body; the example belongs in ## Mock data",
            )
        )


def lint_file(
    path: Path,
    peer_specs: list[Path],
    verify_external: bool,
) -> list[tuple[str, str, str]]:
    """Returns list of (severity, code, message)."""
    findings: list[tuple[str, str, str]] = []
    text = path.read_text(encoding="utf-8")
    ref = parse_metadata_ref(text)
    file_prefix = ref_to_ears_prefix(ref) if ref else None
    parent_ref = split_from_ref(text)
    parent_prefix = ref_to_ears_prefix(parent_ref) if parent_ref else None
    expected_prefix = parent_prefix or file_prefix
    prefix_label = f"Split from {parent_ref}" if parent_ref else f"Metadata Ref {ref}"

    req_block, _structural, sections = split_requirements_and_rest(text)
    if not req_block and not sections:
        findings.append(("error", "NO_REQUIREMENTS", "Missing ## Requirements section"))
        return findings

    # Collect defined IDs with section
    defined: dict[str, str] = {}
    for sec_name, body in sections.items():
        label = "Requirements" if sec_name == "_preamble" else sec_name
        for m in EARS_ID.finditer(body):
            rid = m.group(1)
            if rid in defined:
                findings.append(
                    (
                        "error",
                        "DUPLICATE_ID",
                        f"{rid} defined in both {defined[rid]} and {label}",
                    )
                )
            defined[rid] = label

    for rid, sec in defined.items():
        if not expected_prefix:
            continue
        # Literal R-S06-extra-01 still mismatches the core. R-S-06-01 and R-S06-01
        # share a normalized prefix, so only a real prefix difference warns.
        if rid.startswith(f"R-{expected_prefix}-"):
            core = rid[2:].rsplit("-", 1)[0]
            if core != expected_prefix:
                findings.append(
                    (
                        "error",
                        "ID_REF_MISMATCH",
                        f"{rid} core {core} ≠ expected {expected_prefix}",
                    )
                )
            continue
        if ears_id_prefix(rid) != expected_prefix:
            findings.append(
                (
                    "warning",
                    "ID_PREFIX",
                    f"{rid} in {sec} does not match {prefix_label} (expected R-{expected_prefix}-##)",
                )
            )

    named = [name for name in sections if name != "_preamble"]
    if named:
        for sec in ("Ubiquitous", "Event-driven", "Unwanted"):
            if sec not in sections:
                findings.append(("error", "MISSING_SECTION", f"Missing ### {sec}"))
    elif not defined:
        findings.append(("error", "NO_REQUIREMENTS", "## Requirements has no EARS bullets"))

    if major_section(text, "Code shape") and named:
        findings.append(
            (
                "warning",
                "EARS_HEADINGS",
                "## Requirements still has category headings; list the lines in the order a person meets them, with no headings",
            )
        )

    external_defined, external_by_norm = load_external_catalog(peer_specs)

    # Orphan references: own-prefix IDs must be defined here; others checked against peer specs
    for m in ALL_R_IDS.finditer(text):
        rid = m.group(0)
        if rid in defined:
            continue
        if (
            not parent_prefix
            and expected_prefix
            and rid.startswith(f"R-{expected_prefix}-")
        ):
            findings.append(
                ("error", "ORPHAN_REF", f"Cited {rid} in Requirements but no **{rid}** bullet in this spec")
            )
            continue
        if rid in external_defined:
            continue
        canon = external_by_norm.get(normalize_ears_id(rid))
        if canon:
            findings.append(
                (
                    "error",
                    "CROSS_REF_TYPO",
                    f"Cited {rid} — defined in linked spec as **{canon}** (hyphenation in screen ref segment)",
                )
            )
            continue
        if verify_external:
            findings.append(
                (
                    "warning",
                    "UNRESOLVED_CROSS_REF",
                    f"Cited {rid} not in this spec or any resolved peer under docs/screens/",
                )
            )
        else:
            findings.append(
                (
                    "info",
                    "EXTERNAL_REF",
                    f"Cited {rid} — use --follow-links (and --discover-peers) to verify",
                )
            )

    # Section pattern hygiene. A flat list keeps every bullet in _preamble.
    for sec_name, body in sections.items():
        for line in body.splitlines():
            line = line.strip()
            if not line.startswith("- **R-"):
                continue
            if sec_name == "_preamble":
                idm = EARS_ID.search(line)
                label = idm.group(1) if idm else "?"
                if "WHEN" in line and "SHALL" not in line:
                    findings.append(
                        (
                            "warning",
                            "EVENT_PATTERN",
                            f"{label}: requirement uses WHEN and has no SHALL",
                        )
                    )
                if "WHILE" in line and "SHALL" not in line:
                    findings.append(
                        (
                            "warning",
                            "STATE_PATTERN",
                            f"{label}: requirement uses WHILE and has no SHALL",
                        )
                    )
                continue
            if sec_name == "Event-driven" and "WHEN" not in line:
                idm = EARS_ID.search(line)
                findings.append(
                    (
                        "warning",
                        "EVENT_PATTERN",
                        f"{idm.group(1) if idm else '?'}: Event-driven line lacks WHEN",
                    )
                )
            if sec_name == "State-driven" and "WHILE" not in line:
                idm = EARS_ID.search(line)
                findings.append(
                    (
                        "warning",
                        "STATE_PATTERN",
                        f"{idm.group(1) if idm else '?'}: State-driven line lacks WHILE",
                    )
                )
            if sec_name == "Ubiquitous" and line.upper().startswith("- **R-") and " WHEN " in line.upper():
                idm = EARS_ID.search(line)
                findings.append(
                    (
                        "warning",
                        "UBIQUITOUS_WHEN",
                        f"{idm.group(1) if idm else '?'}: Ubiquitous line uses WHEN (prefer Event-driven)",
                    )
                )

    # Behavior leakage outside Requirements (Mock data may hold the one example).
    # Summary, Layout, and Code shape sit above Requirements, so scan the whole file.
    for sec_match in re.finditer(r"^## ([^\n]+)$", text, re.MULTILINE):
        sec_title = sec_match.group(1)
        if sec_title in ("Requirements", "Mock data"):
            continue
        sec_start = sec_match.end()
        next_m = re.search(r"\n## ", text[sec_start:])
        sec_body = text[sec_start : sec_start + next_m.start()] if next_m else text[sec_start:]
        in_fence = False
        fence_mark = ""
        fence_len = 0
        for line in sec_body.splitlines():
            fence = re.match(r"^(```+|~~~+)", line.strip())
            if fence:
                mark = fence.group(1)
                if not in_fence:
                    in_fence = True
                    fence_mark = mark[0]
                    fence_len = len(mark)
                elif mark[0] == fence_mark and len(mark) >= fence_len:
                    in_fence = False
                continue
            if in_fence:
                continue
            normative = (
                re.search(r"\b(SHALL NOT|SHALL)\b", line)
                if sec_title in ("Summary", "States")
                else SHALL_IN_PROSE.search(line)
            )
            if normative and "→ EARS" not in line and "cite EARS" not in line.lower():
                if re.search(r"\bR-[A-Za-z0-9]+-\d+\b", line):
                    continue
                findings.append(
                    (
                        "warning",
                        "BEHAVIOR_OUTSIDE_EARS",
                        f"## {sec_title}: normative SHALL/WHEN without EARS cite: {line.strip()[:100]}",
                    )
                )

    lint_fit_and_api(text, findings)

    prereq = PREREQ_LINE.search(text)
    if prereq:
        peer_file = prereq.group(2)
        peer_path = (path.parent / f"{peer_file}.md").resolve()
        if not peer_path.is_file():
            findings.append(("warning", "MISSING_PREREQ", f"Prerequisite file not found: {peer_path}"))

    return findings


def collect_prerequisite_path(path: Path) -> Path | None:
    text = path.read_text(encoding="utf-8")
    prereq = PREREQ_LINE.search(text)
    if not prereq:
        return None
    peer_path = (path.parent / f"{prereq.group(2)}.md").resolve()
    return peer_path if peer_path.is_file() else None


def resolve_peer_specs(path: Path, discover_peers: bool) -> list[Path]:
    peers: list[Path] = []
    prereq = collect_prerequisite_path(path)
    if prereq:
        peers.append(prereq)
    if discover_peers:
        screens_root = find_screens_root(path)
        for p in discover_peer_specs(path, screens_root):
            if p not in peers:
                peers.append(p)
    return peers


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint EARS screen specs (docs/screens template)")
    parser.add_argument("paths", nargs="+", type=Path, help="Screen spec markdown files")
    parser.add_argument(
        "--follow-links",
        action="store_true",
        help="Verify cross-screen R-* cites (prerequisite + optional --discover-peers)",
    )
    parser.add_argument(
        "--discover-peers",
        action="store_true",
        help="Resolve peer specs from cited R-* id prefixes via docs/screens Metadata Ref",
    )
    args = parser.parse_args()

    total_errors = 0
    total_warnings = 0
    paths: list[Path] = [p.resolve() for p in args.paths]
    verify = args.follow_links or args.discover_peers

    for path in paths:
        if not path.is_file():
            print(f"ERROR: not found: {path}", file=sys.stderr)
            total_errors += 1
            continue
        peer_specs = resolve_peer_specs(path, discover_peers=args.discover_peers) if verify else []
        if verify and peer_specs:
            names = ", ".join(p.name for p in peer_specs)
            print(f"\n--- peers for {path.name}: {names} ---")
        findings = lint_file(path, peer_specs, verify_external=verify)
        errors = [f for f in findings if f[0] == "error"]
        warnings = [f for f in findings if f[0] == "warning"]
        total_errors += len(errors)
        total_warnings += len(warnings)
        print(f"\n=== {path.name} ({len(errors)} errors, {len(warnings)} warnings) ===")
        for sev, code, msg in findings:
            print(f"  [{sev.upper()}] {code}: {msg}")

    print(f"\nTotal: {total_errors} errors, {total_warnings} warnings")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())
