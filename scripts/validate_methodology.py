"""Smoke validator for the public methodology export.

Checks required files, required JSON keys, selected enums, and
public-language patterns. Intentionally dependency-free; NOT a full
JSON Schema (Draft 2020-12) validator.
"""

from __future__ import annotations

import json
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_ROOT_FILES = [
    "README.md",
    "REPRODUCE.md",
    "LICENSE",
    "CITATION.cff",
]

REQUIRED_TEMPLATE_FILES = [
    "templates/project/PROBLEM_INTAKE.md",
    "templates/project/SOURCE_LOCK.md",
    "templates/project/ROUTE_PLAN.md",
    "templates/project/EXPERIMENT_LEDGER.md",
    "templates/project/CLAIM_LEDGER.md",
    "templates/project/RED_TEAM_REPORT.md",
    "templates/project/PUBLIC_CLAIM_BOUNDARY.md",
    "templates/project/README_REVIEWER.md",
    "templates/paper_package/README.md",
]

REQUIRED_EXAMPLES = [
    "examples/minimal_project/problem_intake.json",
    "examples/minimal_project/source_lock.json",
    "examples/minimal_project/route_plan.json",
    "examples/minimal_project/experiment_ledger.json",
    "examples/minimal_project/claim_ledger.json",
    "examples/minimal_project/red_team_report.json",
    "examples/minimal_project/public_claim_boundary.json",
    "examples/finite_replay_toy/claim_ledger.json",
    "examples/finite_replay_toy/experiment_ledger.json",
]

CLAIM_LEVELS = [
    "CL0_observation",
    "CL1_computational_evidence",
    "CL2_finite_replay",
    "CL3_certified_finite_result",
    "CL4_theorem_import",
    "CL5_internal_theorem",
    "CL6_formal_proof",
    "CLB_blocked",
    "CLO_obligation",
    "CLN_bounded_negative",
    "CLW_watch",
    "CLM_metadata",
]

SCHEMA_MAP = {
    "problem_intake.json": "problem_intake.schema.json",
    "source_lock.json": "source_lock.schema.json",
    "route_plan.json": "route_plan.schema.json",
    "experiment_ledger.json": "experiment_ledger.schema.json",
    "claim_ledger.json": "claim_ledger.schema.json",
    "red_team_report.json": "red_team_report.schema.json",
    "public_claim_boundary.json": "public_claim_boundary.schema.json",
    "paper_package_manifest.json": "paper_package_manifest.schema.json",
}

TEXT_EXTENSIONS = {".bib", ".cff", ".json", ".md", ".py", ".tex", ".txt", ".yaml", ".yml"}

PRIVATE_PATTERNS = [
    re.compile(r"\bP:/", re.IGNORECASE),
    re.compile(r"\bC:/", re.IGNORECASE),
    re.compile(r"FRAMEWORK/", re.IGNORECASE),
    re.compile(r"\bHAN\b"),
]

FORBIDDEN_PATTERNS = [
    re.compile(r"autonomous theorem prover", re.IGNORECASE),
    re.compile(r"agent-approved theorem", re.IGNORECASE),
    re.compile(r"agent approves claims", re.IGNORECASE),
    re.compile(r"finite replay proves", re.IGNORECASE),
    re.compile(r"metadata proof", re.IGNORECASE),
    re.compile(r"full internal runtime", re.IGNORECASE),
]

GUARDRAIL_MARKERS = (
    "avoid",
    "blocked",
    "do not",
    "forbidden",
    "must not",
    "must_not_say",
    "not ",
    "red team",
    "red-team",
    "re.compile",
    "unsafe public wording",
)


@dataclass(frozen=True)
class Issue:
    severity: str
    path: str
    message: str


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_package_path(base: Path, raw: str) -> Path | None:
    candidate = Path(raw)
    if not raw or candidate.drive or candidate.is_absolute() or ".." in candidate.parts or "\\" in raw:
        return None
    target = (base / candidate).resolve()
    root = ROOT.resolve()
    if target != root and root not in target.parents:
        return None
    return target


def validate_paper_integrity() -> tuple[list[Issue], int]:
    issues: list[Issue] = []
    manifest_path = ROOT / "paper" / "paper_package_manifest.json"
    checksums_path = ROOT / "paper" / "SHA256SUMS.txt"

    try:
        manifest = load_json(manifest_path)
    except (OSError, json.JSONDecodeError) as exc:
        return [Issue("fail", rel(manifest_path), f"cannot read manifest: {exc}")], 0

    for artifact in manifest.get("artifacts", []):
        expected = artifact.get("sha256")
        if expected is None:
            continue
        raw = str(artifact.get("path", ""))
        target = safe_package_path(ROOT, raw)
        if target is None or not target.is_file():
            issues.append(Issue("fail", rel(manifest_path), f"unsafe or missing artifact path: {raw}"))
            continue
        if not re.fullmatch(r"[0-9a-f]{64}", str(expected)):
            issues.append(Issue("fail", rel(manifest_path), f"malformed sha256 for {raw}"))
            continue
        actual = sha256(target)
        if actual != expected:
            issues.append(Issue("fail", rel(manifest_path), f"sha256 mismatch for {raw}"))

    expected_names = {
        "gate_disciplined_computational_mathematics.tex",
        "refs.bib",
        "gate_disciplined_computational_mathematics.pdf",
        "BUILD.md",
        "README.md",
        "paper_package_manifest.json",
    }
    observed: dict[str, str] = {}
    try:
        lines = checksums_path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return issues + [Issue("fail", rel(checksums_path), f"cannot read checksums: {exc}")], 0

    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  ([^\\]+)", line)
        if match is None:
            issues.append(Issue("fail", rel(checksums_path), f"malformed row: {line}"))
            continue
        digest, name = match.groups()
        if name in observed:
            issues.append(Issue("fail", rel(checksums_path), f"duplicate path: {name}"))
            continue
        observed[name] = digest

    if set(observed) != expected_names:
        issues.append(
            Issue(
                "fail",
                rel(checksums_path),
                f"payload mismatch: expected {sorted(expected_names)}, observed {sorted(observed)}",
            )
        )
    for name, expected in observed.items():
        target = safe_package_path(ROOT / "paper", name)
        if target is None or not target.is_file():
            issues.append(Issue("fail", rel(checksums_path), f"unsafe or missing path: {name}"))
            continue
        if sha256(target) != expected:
            issues.append(Issue("fail", rel(checksums_path), f"sha256 mismatch for {name}"))
    return issues, len(observed)


def schema_required_keys(schema: dict[str, Any]) -> set[str]:
    required = schema.get("required", [])
    if not isinstance(required, list):
        return set()
    return {str(item) for item in required}


def validate_required_keys(path: Path, data: Any, schema: dict[str, Any]) -> list[Issue]:
    if not isinstance(data, dict):
        return [Issue("fail", rel(path), "JSON example must be an object")]
    missing = schema_required_keys(schema) - set(data)
    if missing:
        return [Issue("fail", rel(path), f"missing required keys: {sorted(missing)}")]
    return []


def validate_enum_items(path: Path, data: Any) -> list[Issue]:
    issues: list[Issue] = []
    if path.name == "claim_ledger.json" and isinstance(data, dict):
        for claim in data.get("claims", []):
            level = claim.get("claim_level")
            if level not in CLAIM_LEVELS:
                issues.append(Issue("fail", rel(path), f"unknown claim_level: {level}"))
            status = claim.get("status")
            if status not in {"draft", "active", "promoted", "blocked", "retired"}:
                issues.append(Issue("fail", rel(path), f"unknown claim status: {status}"))
    if path.name == "experiment_ledger.json" and isinstance(data, dict):
        for experiment in data.get("experiments", []):
            status = experiment.get("status")
            if status not in {"pass", "fail", "partial", "inconclusive"}:
                issues.append(Issue("fail", rel(path), f"unknown experiment status: {status}"))
    return issues


def validate_json_files() -> list[Issue]:
    issues: list[Issue] = []
    schemas = {path.name: load_json(path) for path in sorted((ROOT / "schemas").glob("*.json"))}
    for path in sorted(ROOT.rglob("*.json")):
        try:
            data = load_json(path)
        except json.JSONDecodeError as exc:
            issues.append(Issue("fail", rel(path), f"invalid JSON at line {exc.lineno}: {exc.msg}"))
            continue
        schema_name = SCHEMA_MAP.get(path.name)
        if schema_name and schema_name in schemas:
            issues.extend(validate_required_keys(path, data, schemas[schema_name]))
            issues.extend(validate_enum_items(path, data))
    return issues


def validate_required_paths(paths: list[str], label: str) -> list[Issue]:
    issues: list[Issue] = []
    for name in paths:
        path = ROOT / name
        if not path.exists():
            issues.append(Issue("fail", name, f"missing required {label}"))
    return issues


def is_guardrail_context(lines: list[str], index: int) -> bool:
    context = "\n".join(lines[max(0, index - 5) : min(len(lines), index + 6)]).lower()
    return any(marker in context for marker in GUARDRAIL_MARKERS)


def scan_public_language() -> list[Issue]:
    issues: list[Issue] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        for index, line in enumerate(lines):
            for pattern in PRIVATE_PATTERNS:
                if pattern.search(line) and not is_guardrail_context(lines, index):
                    issues.append(Issue("fail", rel(path), f"private path-like text: {line.strip()}"))
            for pattern in FORBIDDEN_PATTERNS:
                if pattern.search(line) and not is_guardrail_context(lines, index):
                    issues.append(Issue("fail", rel(path), f"unsafe public wording: {line.strip()}"))
    return issues


def validate_claim_level_doc() -> list[Issue]:
    path = ROOT / "docs" / "CLAIM_LEVELS.md"
    text = path.read_text(encoding="utf-8")
    return [
        Issue("fail", rel(path), f"missing claim level {level}")
        for level in CLAIM_LEVELS
        if level not in text
    ]


def main() -> int:
    issues: list[Issue] = []
    issues.extend(validate_required_paths(REQUIRED_ROOT_FILES, "root file"))
    issues.extend(validate_required_paths(REQUIRED_TEMPLATE_FILES, "template file"))
    issues.extend(validate_required_paths(REQUIRED_EXAMPLES, "example file"))
    issues.extend(validate_json_files())
    issues.extend(validate_claim_level_doc())
    issues.extend(scan_public_language())
    integrity_issues, paper_checksum_count = validate_paper_integrity()
    issues.extend(integrity_issues)

    if issues:
        print("papp-methodology validation: fail")
        for issue in issues:
            print(f"{issue.severity.upper()} {issue.path}: {issue.message}")
        return 1

    json_count = len(list(ROOT.rglob("*.json")))
    print(f"paper-package integrity: pass ({paper_checksum_count} files)")
    print(
        "papp-methodology validation: pass "
        f"({json_count} JSON files, {len(REQUIRED_TEMPLATE_FILES)} templates, "
        f"{len(REQUIRED_EXAMPLES)} example files)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
