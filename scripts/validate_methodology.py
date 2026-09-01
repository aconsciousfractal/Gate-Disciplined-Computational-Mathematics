"""Read-only validator for the public PAPP Method Reference package.

The validator checks the declared inventory, version identity, JSON Schemas,
cross-record references, exact review subjects, distribution contracts, digests,
public-language boundaries, path leaks, and paper-package integrity.  It uses
Draft 2020-12 validation when ``jsonschema`` is installed and reports an
explicit required-key/enum fallback otherwise.

Passing these checks establishes only the predicates named above.  It does not
establish mathematical validity, review independence, adoption, or release
authority.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[1]
TARGET_VERSION = "v0.2.0"
DEPRECATED_TARGET_VERSION = f"{TARGET_VERSION}-draft"
TARGET_DOCUMENT_STATUS = "versioned_reference"
TARGET_DISTRIBUTION_STATE_SOURCE = "external_git_history_or_distribution_receipt"
TARGET_OWNER_AUTHORITY_SOURCE = "separate_external_owner_event"
BASELINE_VERSION = "v0.1.1-public-draft"
BASELINE_COMMIT = "8c591454ef62d06fd024c196e002b60f068b2b09"
BASELINE_RELEASE_DATE = "2026-08-03"
TARGET_PROJECT = "papp-method-reference-publication"
MANIFEST_PATH = "paper/paper_package_manifest.json"
CHECKSUM_PATH = "paper/SHA256SUMS.txt"
CONTROL_PATHS = {MANIFEST_PATH, CHECKSUM_PATH}
CHECKSUM_ARTIFACT_ID = "papp-method-reference-checksum-set"
GOVERNED_CLAIM_IDS = {"PMR-C001", "PMR-C002", "PMR-C003", "PMR-C004"}
REQUIRED_REVIEW_CHECK_IDS = tuple(f"RT-{index}" for index in range(1, 19))
SUBJECT_CANONICALIZATION = (
    "json-nfc-utf8-sort-keys-compact-exact-five-field-subject-refs-global-posix-utf8-bytewise-locator-order-v2"
)
PATH_ORDERING = "global_posix_utf8_bytewise_path_order_v1"
SUBJECT_REF_KEYS = (
    "record_id",
    "locator",
    "revision",
    "digest_algorithm",
    "digest",
)
GENERATED_SUFFIXES = {
    ".aux", ".bbl", ".blg", ".fdb_latexmk", ".fls", ".log", ".out",
    ".pyc", ".pyo", ".synctex.gz", ".toc",
}
GENERATED_NAMES = {".DS_Store", "Thumbs.db"}
PRIVATE_ID_SENTINEL_PATTERN = re.compile(
    r"PRIVATE-(?:CANDIDATE|AUTHORITY|DECISION)-[A-Z0-9-]+"
)

PROFILE_IDS = [
    "core",
    "source_provenance",
    "replay",
    "certificate",
    "theorem_import",
    "formal_proof",
    "negative_route",
    "agent_exposure",
    "software_capability",
    "public_release",
]

LOGICAL_ENTITY_IDS = {
    "work",
    "source",
    "production",
    "artifact",
    "statement",
    "applicability",
    "claim",
    "review",
    "authority",
    "release",
}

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

POSITIVE_CLAIM_RANK = {
    "CL0_observation": 0,
    "CL1_computational_evidence": 1,
    "CL2_finite_replay": 2,
    "CL3_certified_finite_result": 3,
    "CL4_theorem_import": 4,
    "CL5_internal_theorem": 5,
    "CL6_formal_proof": 6,
}

SCHEMA_MAP = {
    "problem_intake.json": "problem_intake.schema.json",
    "source_lock.json": "source_lock.schema.json",
    "route_plan.json": "route_plan.schema.json",
    "experiment_ledger.json": "experiment_ledger.schema.json",
    "claim_ledger.json": "claim_ledger.schema.json",
    "red_team_report.json": "red_team_report.schema.json",
    "review_receipt.json": "review_receipt.schema.json",
    "public_claim_boundary.json": "public_claim_boundary.schema.json",
    "paper_package_manifest.json": "paper_package_manifest.schema.json",
    "software_capability.json": "software_capability.schema.json",
    "agent_exposure.json": "agent_exposure.schema.json",
}

RECORD_SCHEMA_MAP = {
    "problem_intake": "problem_intake.schema.json",
    "source_lock": "source_lock.schema.json",
    "route_plan": "route_plan.schema.json",
    "experiment_ledger": "experiment_ledger.schema.json",
    "claim_ledger": "claim_ledger.schema.json",
    "red_team_report": "red_team_report.schema.json",
    "review_receipt": "review_receipt.schema.json",
    "public_claim_boundary": "public_claim_boundary.schema.json",
    "paper_package_manifest": "paper_package_manifest.schema.json",
    "software_capability": "software_capability.schema.json",
    "agent_exposure": "agent_exposure.schema.json",
}

TEXT_EXTENSIONS = {
    ".bib",
    ".cff",
    ".json",
    ".md",
    ".py",
    ".tex",
    ".txt",
    ".yaml",
    ".yml",
}

PRIVATE_PATH_PATTERNS = [
    re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\s`\"'<>]+"),
    re.compile(r"\\\\[A-Za-z0-9_.-]+\\[^\s`\"'<>]+"),
    re.compile(r"(?<![A-Za-z0-9:])/(?:home|Users|root)/[A-Za-z0-9_.-]+(?:/[^\s`\"'<>]*)?"),
    re.compile(r"(?<![A-Za-z0-9:])/mnt/[A-Za-z]/(?:Users|home)/[^\s`\"'<>]+"),
]

FORBIDDEN_LANGUAGE_PATTERNS = [
    re.compile(r"autonomous theorem prover", re.IGNORECASE),
    re.compile(r"agent-approved theorem", re.IGNORECASE),
    re.compile(r"agent approves claims", re.IGNORECASE),
    re.compile(r"finite replay proves", re.IGNORECASE),
    re.compile(r"metadata proof", re.IGNORECASE),
    re.compile(r"full internal runtime", re.IGNORECASE),
]

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\bghp_[A-Za-z0-9]{36,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|secret|token|password)\s*[:=]\s*[\"']?[A-Za-z0-9_./+=-]{16,}"
    ),
]

GUARDRAIL_HEADINGS = {
    "avoid",
    "do not say",
    "forbidden promotions",
    "nonclaims",
    "non-claims",
    "public claim boundary",
    "scope boundary",
    "unsupported operations",
}

JSON_GUARDRAIL_FIELDS = {
    "defeaters_or_blockers",
    "forbidden",
    "must_not_say",
    "negative_evidence",
    "nonclaims",
    "proof_obligations",
    "risk_of_overclaim",
    "stop_conditions",
    "unsupported_operations",
    "what_cannot_be_said",
    "what_is_not_claimed",
}

SAME_LINE_GUARDRAILS = (
    "must not",
    "do not",
    "does not",
    "cannot",
    "not an ",
    "forbidden",
    "what_cannot_be_said",
    '"must_not_say"',
    '"nonclaims"',
    '"unsupported_operations"',
    "re.compile",
)


@dataclass(frozen=True)
class Issue:
    code: str
    path: str
    message: str
    severity: str = "fail"


@dataclass
class ValidationReport:
    issues: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    schema_mode: str = "unknown"
    schema_count: int = 0
    instance_count: int = 0
    checksum_count: int = 0
    manifest_artifact_count: int = 0
    review_subject_count: int = 0
    external_receipt_binding_checked: bool = False
    external_receipt_subject_digest: str | None = None

    @property
    def ok(self) -> bool:
        return not self.issues

    def fail(self, code: str, path: str, message: str) -> None:
        self.issues.append(Issue(code, path, message, "fail"))

    def warn(self, code: str, path: str, message: str) -> None:
        self.warnings.append(Issue(code, path, message, "warning"))


def rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def is_generated_public_path(relative_path: str) -> bool:
    path = Path(relative_path)
    if any(part in {".git", "__pycache__"} for part in path.parts):
        return True
    if path.name in GENERATED_NAMES:
        return True
    return any(relative_path.endswith(suffix) for suffix in GENERATED_SUFFIXES)


def discover_payload_paths(root: Path) -> list[str]:
    paths: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        item = rel(path, root)
        if item in CONTROL_PATHS or is_generated_public_path(item):
            continue
        paths.append(item)
    return sorted(paths, key=lambda item: item.encode("utf-8"))


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(
            handle,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_json_constant,
        )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def posix_sorted(paths: list[str]) -> list[str]:
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate path in canonical path set")
    for path in paths:
        candidate = Path(path)
        if not path or "\\" in path or candidate.is_absolute() or ".." in candidate.parts:
            raise ValueError(f"unsafe non-POSIX repository path: {path!r}")
    return sorted(paths, key=lambda item: item.encode("utf-8"))


def canonical_subject_refs(subject_refs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    expected_keys = set(SUBJECT_REF_KEYS)
    projected: list[dict[str, Any]] = []
    for index, row in enumerate(subject_refs):
        if set(row) != expected_keys:
            raise ValueError(
                f"subject reference {index} must contain exactly {list(SUBJECT_REF_KEYS)!r}"
            )
        projected.append({key: row[key] for key in SUBJECT_REF_KEYS})
        for key in SUBJECT_REF_KEYS:
            value = row[key]
            if not isinstance(value, str):
                raise ValueError(f"subject reference {index}.{key} must be a string")
            if unicodedata.normalize("NFC", value) != value:
                raise ValueError(f"subject reference {index}.{key} must be NFC-normalized")
    locators = [row.get("locator") for row in projected]
    if any(not isinstance(locator, str) for locator in locators):
        raise ValueError("every subject reference requires a string locator")
    ordered = posix_sorted([str(locator) for locator in locators])
    by_locator = {str(row["locator"]): row for row in projected}
    return [by_locator[locator] for locator in ordered]


def canonical_subject_digest(subject_refs: list[dict[str, Any]]) -> str:
    payload = json.dumps(
        canonical_subject_refs(subject_refs),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def canonical_candidate_revision(root: Path) -> str:
    """Derive one revision label from the exact M+S control bytes."""

    material = (
        b"PAPP-CANDIDATE-REVISION-V1\x00"
        + bytes.fromhex(sha256(root / MANIFEST_PATH))
        + bytes.fromhex(sha256(root / CHECKSUM_PATH))
    )
    return f"{TARGET_PROJECT}@sha256:{hashlib.sha256(material).hexdigest()}"


def safe_relative_path(root: Path, raw: str) -> Path | None:
    candidate = Path(raw)
    if (
        not raw
        or candidate.drive
        or candidate.is_absolute()
        or ".." in candidate.parts
        or "\\" in raw
    ):
        return None
    target = (root / candidate).resolve()
    resolved_root = root.resolve()
    if target != resolved_root and resolved_root not in target.parents:
        return None
    return target


def safe_paper_checksum_path(root: Path, raw: str) -> Path | None:
    if "/" in raw or "\\" in raw or raw in {"", ".", ".."}:
        return None
    return safe_relative_path(root / "paper", raw)


def scan_text(path_label: str, text: str) -> list[Issue]:
    """Scan one public text value without broad neighbouring-line exemptions."""

    issues: list[Issue] = []
    lines = text.splitlines()
    current_heading = ""
    for index, line in enumerate(lines, start=1):
        heading_match = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if heading_match:
            current_heading = heading_match.group(1).strip().lower()

        for pattern in PRIVATE_PATH_PATTERNS:
            match = pattern.search(line)
            if match:
                issues.append(
                    Issue(
                        "PAPP-PATH-001",
                        path_label,
                        f"line {index}: private path-like text: {match.group(0)}",
                    )
                )

        for pattern in SECRET_PATTERNS:
            if pattern.search(line):
                issues.append(
                    Issue(
                        "PAPP-INTEGRITY-001",
                        path_label,
                        f"line {index}: high-signal secret-like material is forbidden",
                    )
                )

        guardrail = current_heading in GUARDRAIL_HEADINGS or any(
            marker in line.lower() for marker in SAME_LINE_GUARDRAILS
        )
        for pattern in FORBIDDEN_LANGUAGE_PATTERNS:
            if pattern.search(line) and not guardrail:
                issues.append(
                    Issue(
                        "PAPP-LANGUAGE-001",
                        path_label,
                        f"line {index}: unsafe public wording outside an explicit guardrail: {line.strip()}",
                    )
                )
    return issues


def scan_json_strings(path_label: str, value: Any, key_path: tuple[str, ...] = ()) -> list[Issue]:
    """Scan structured JSON strings with field-aware language exemptions."""

    issues: list[Issue] = []
    if isinstance(value, dict):
        for key, child in value.items():
            issues.extend(scan_json_strings(path_label, child, key_path + (str(key),)))
        return issues
    if isinstance(value, list):
        for index, child in enumerate(value):
            issues.extend(scan_json_strings(path_label, child, key_path + (str(index),)))
        return issues
    if not isinstance(value, str):
        return issues

    locator = "/".join(key_path) or "<root>"
    for pattern in PRIVATE_PATH_PATTERNS:
        match = pattern.search(value)
        if match:
            issues.append(
                Issue(
                    "PAPP-PATH-001",
                    path_label,
                    f"JSON field {locator}: private path-like text: {match.group(0)}",
                )
            )

    for pattern in SECRET_PATTERNS:
        if pattern.search(value):
            issues.append(
                Issue(
                    "PAPP-INTEGRITY-001",
                    path_label,
                    f"JSON field {locator}: high-signal secret-like material is forbidden",
                )
            )

    guardrail = any(part in JSON_GUARDRAIL_FIELDS for part in key_path)
    for pattern in FORBIDDEN_LANGUAGE_PATTERNS:
        if pattern.search(value) and not guardrail:
            issues.append(
                Issue(
                    "PAPP-LANGUAGE-001",
                    path_label,
                    f"JSON field {locator}: unsafe public wording outside an explicit guardrail: {value}",
                )
            )
    return issues


def scan_public_text(root: Path, report: ValidationReport) -> None:
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = rel(path, root)
        if relative.startswith(".git/") or "__pycache__" in path.parts or path.suffix.lower() == ".pyc":
            continue
        raw = path.read_bytes()
        if raw.startswith(b"version https://git-lfs.github.com/spec/v1"):
            report.fail("PAPP-INTEGRITY-001", relative, "Git LFS pointer is forbidden in the public package")
        if b"\xef\xbf\xbd" in raw:
            report.fail("PAPP-INTEGRITY-001", relative, "Unicode replacement character U+FFFD is forbidden in the public package")

        if path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        if relative.startswith("tests/") or relative == "scripts/validate_methodology.py":
            continue
        text = raw.decode("utf-8", errors="replace")
        if path.suffix.lower() == ".json":
            try:
                report.issues.extend(scan_json_strings(relative, json.loads(text)))
            except json.JSONDecodeError:
                report.issues.extend(scan_text(relative, text))
        else:
            report.issues.extend(scan_text(relative, text))


def validate_inventory(root: Path, profile: dict[str, Any], report: ValidationReport) -> None:
    inventory = profile.get("public_inventory")
    if not isinstance(inventory, dict):
        report.fail("PAPP-INVENTORY-001", "method_profile.json", "missing public_inventory object")
        return

    expected_categories = {"schemas", "templates", "examples", "documents", "tooling", "records"}
    if set(inventory) != expected_categories:
        report.fail(
            "PAPP-INVENTORY-001",
            "method_profile.json",
            f"inventory categories must be {sorted(expected_categories)}, observed {sorted(inventory)}",
        )

    seen: set[str] = set()
    for category in sorted(expected_categories):
        rows = inventory.get(category, [])
        if not isinstance(rows, list):
            report.fail("PAPP-INVENTORY-001", "method_profile.json", f"{category} must be an array")
            continue
        for raw in rows:
            if not isinstance(raw, str):
                report.fail("PAPP-INVENTORY-001", "method_profile.json", f"non-string {category} entry")
                continue
            target = safe_relative_path(root, raw)
            if target is None:
                report.fail("PAPP-INVENTORY-001", "method_profile.json", f"unsafe inventory path: {raw}")
                continue
            if raw in seen:
                report.fail("PAPP-INVENTORY-001", "method_profile.json", f"duplicate inventory path: {raw}")
            seen.add(raw)
            if not target.is_file():
                report.fail("PAPP-INVENTORY-001", raw, "declared inventory file is missing")

    actual = {
        "schemas": {rel(p, root) for p in (root / "schemas").glob("*.schema.json")},
        "templates": {rel(p, root) for p in (root / "templates").rglob("*.md")},
        "examples": {rel(p, root) for p in (root / "examples").rglob("*.json")},
        "documents": {
            rel(p, root)
            for p in [
                root / "README.md",
                root / "README_REVIEWER.md",
                root / "REPRODUCE.md",
                root / "CHANGELOG.md",
            ]
            + list((root / "docs").glob("*.md"))
            if p.is_file()
        },
        "tooling": {
            rel(p, root)
            for p in list((root / "scripts").glob("*.py")) + list((root / "tests").glob("*.py"))
            if p.is_file()
        },
        "records": {rel(p, root) for p in (root / "records").rglob("*.json")},
    }
    for category, observed in actual.items():
        declared = set(_strings(inventory.get(category)))
        if declared != observed:
            report.fail(
                "PAPP-INVENTORY-001",
                "method_profile.json",
                f"{category} inventory mismatch; missing={sorted(observed - declared)}, stale={sorted(declared - observed)}",
            )

    for required in ["LICENSE", "CITATION.cff", "method_profile.json"]:
        if not (root / required).is_file():
            report.fail("PAPP-INVENTORY-001", required, "required root file is missing")


def validate_identity(root: Path, profile: dict[str, Any], report: ValidationReport) -> None:
    expected = {
        "profile_id": "papp-method-reference",
        "reader_facing_name": "PAPP Method Reference",
        "document_version": TARGET_VERSION,
        "document_status": TARGET_DOCUMENT_STATUS,
        "distribution_state_source": TARGET_DISTRIBUTION_STATE_SOURCE,
        "owner_authority_source": TARGET_OWNER_AUTHORITY_SOURCE,
    }
    for key, value in expected.items():
        if profile.get(key) != value:
            report.fail("PAPP-IDENTITY-001", "method_profile.json", f"{key} must be {value!r}")
    if "draft_date" in profile:
        report.fail("PAPP-IDENTITY-001", "method_profile.json", "versioned reference must not carry transient draft_date metadata")

    baseline = profile.get("predecessor_public_baseline", {})
    if baseline != {
        "version": BASELINE_VERSION,
        "commit": BASELINE_COMMIT,
        "release_date": BASELINE_RELEASE_DATE,
    }:
        report.fail("PAPP-IDENTITY-001", "method_profile.json", "predecessor public baseline identity mismatch")

    profiles = profile.get("profiles", [])
    profile_ids = [row.get("profile_id") for row in profiles if isinstance(row, dict)]
    if profile_ids != PROFILE_IDS:
        report.fail(
            "PAPP-IDENTITY-001",
            "method_profile.json",
            f"profile catalog/order mismatch: {profile_ids}",
        )

    spine = profile.get("record_spine", {})
    entities = spine.get("logical_entities", {}) if isinstance(spine, dict) else {}
    if set(entities) != LOGICAL_ENTITY_IDS:
        report.fail(
            "PAPP-IDENTITY-001",
            "method_profile.json",
            f"logical entity mapping mismatch: {sorted(entities)}",
        )
    if "serialized record" not in str(spine.get("contract_note", "")).lower():
        report.fail("PAPP-IDENTITY-001", "method_profile.json", "logical entities must be distinguished from serialized record contracts")

    raw_profile = (root / "method_profile.json").read_text(encoding="utf-8")
    if PRIVATE_ID_SENTINEL_PATTERN.search(raw_profile):
        report.fail("PAPP-IDENTITY-001", "method_profile.json", "synthetic private identifier sentinel leaked into the public profile")

    markers = {
        "README.md": ["PAPP Method Reference", TARGET_VERSION, BASELINE_VERSION, TARGET_DOCUMENT_STATUS],
        "REPRODUCE.md": [TARGET_VERSION, BASELINE_VERSION],
        "CHANGELOG.md": [TARGET_VERSION, BASELINE_VERSION],
        "docs/EXPORT_MANIFEST.md": [TARGET_VERSION, BASELINE_VERSION, BASELINE_COMMIT],
    }
    for relative, required_markers in markers.items():
        path = root / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for marker in required_markers:
            if marker not in text:
                report.fail("PAPP-IDENTITY-001", relative, f"missing identity marker: {marker}")

    citation_path = root / "CITATION.cff"
    if citation_path.is_file():
        citation = citation_path.read_text(encoding="utf-8")
        if re.search(r"(?m)^date-released:", citation):
            report.fail("PAPP-IDENTITY-001", "CITATION.cff", "payload citation metadata must not embed a mutable distribution date")
        if TARGET_VERSION not in citation or BASELINE_VERSION not in citation:
            report.fail("PAPP-IDENTITY-001", "CITATION.cff", "citation must identify the versioned reference and its predecessor baseline")

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        relative = rel(path, root)
        if relative.startswith(".git/"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if DEPRECATED_TARGET_VERSION in text:
            report.fail("PAPP-IDENTITY-001", relative, "deprecated current-version draft suffix is forbidden; use v0.2.0")

    paper_manifest_path = root / "paper" / "paper_package_manifest.json"
    if paper_manifest_path.is_file():
        try:
            paper_manifest = load_json(paper_manifest_path)
        except (OSError, json.JSONDecodeError):
            return
        if paper_manifest.get("version") != TARGET_VERSION:
            report.fail("PAPP-IDENTITY-001", rel(paper_manifest_path, root), "paper manifest version mismatch")
        if paper_manifest.get("method_version") != TARGET_VERSION:
            report.fail("PAPP-IDENTITY-001", rel(paper_manifest_path, root), "paper manifest method_version mismatch")
        if paper_manifest.get("document_status") != TARGET_DOCUMENT_STATUS:
            report.fail("PAPP-IDENTITY-001", rel(paper_manifest_path, root), "paper manifest document_status mismatch")
        if "release_status" in paper_manifest or "release_evidence" in paper_manifest:
            report.fail("PAPP-IDENTITY-001", rel(paper_manifest_path, root), "paper manifest must not embed mutable review, authority, or distribution state")


def schema_required_keys(schema: dict[str, Any]) -> set[str]:
    required = schema.get("required", [])
    return {str(item) for item in required} if isinstance(required, list) else set()


def fallback_validate(path: Path, data: Any, schema: dict[str, Any], root: Path, report: ValidationReport) -> None:
    if not isinstance(data, dict):
        report.fail("PAPP-SCHEMA-001", rel(path, root), "JSON instance must be an object")
        return
    missing = schema_required_keys(schema) - set(data)
    if missing:
        report.fail("PAPP-SCHEMA-001", rel(path, root), f"fallback missing required keys: {sorted(missing)}")

    if path.name == "claim_ledger.json":
        rows = data.get("claims", [])
        if not isinstance(rows, list):
            report.fail("PAPP-SCHEMA-001", rel(path, root), "fallback claims must be an array")
            rows = []
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                report.fail("PAPP-SCHEMA-001", rel(path, root), f"fallback claims/{index} must be an object")
                continue
            if row.get("claim_level") not in CLAIM_LEVELS:
                report.fail("PAPP-SCHEMA-001", rel(path, root), f"fallback unknown claim_level: {row.get('claim_level')}")
            if row.get("knowledge_status") not in {"known_supported", "known_unsupported", "unknown", "not_applicable"}:
                report.fail("PAPP-SCHEMA-001", rel(path, root), f"fallback unknown knowledge_status: {row.get('knowledge_status')}")
    if path.name == "experiment_ledger.json":
        rows = data.get("experiments", [])
        if not isinstance(rows, list):
            report.fail("PAPP-SCHEMA-001", rel(path, root), "fallback experiments must be an array")
            rows = []
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                report.fail("PAPP-SCHEMA-001", rel(path, root), f"fallback experiments/{index} must be an object")
                continue
            if row.get("status") not in {"pass", "fail", "partial", "inconclusive"}:
                report.fail("PAPP-SCHEMA-001", rel(path, root), f"fallback unknown experiment status: {row.get('status')}")
    if path.name == "route_plan.json" and not isinstance(data.get("routes"), list):
        report.fail("PAPP-SCHEMA-001", rel(path, root), "fallback routes must be an array")


def validate_json_instances(root: Path, report: ValidationReport, force_fallback: bool = False) -> list[tuple[Path, dict[str, Any]]]:
    schemas: dict[str, dict[str, Any]] = {}
    for path in sorted((root / "schemas").glob("*.schema.json")):
        try:
            schemas[path.name] = load_json(path)
        except (OSError, json.JSONDecodeError) as exc:
            report.fail("PAPP-JSON-001", rel(path, root), f"cannot read schema JSON: {exc}")
    report.schema_count = len(schemas)

    jsonschema_module: Any | None = None
    if not force_fallback:
        try:
            import jsonschema as imported_jsonschema

            jsonschema_module = imported_jsonschema
        except ImportError:
            jsonschema_module = None

    if jsonschema_module is None:
        report.schema_mode = "DEGRADED_NOT_CONFORMANCE"
        report.fail(
            "PAPP-SCHEMA-002",
            "schemas/",
            "jsonschema is unavailable; fallback diagnostics ran but conformance fails closed",
        )
    else:
        report.schema_mode = "draft-2020-12-full"
        for name, schema in schemas.items():
            try:
                jsonschema_module.Draft202012Validator.check_schema(schema)
            except jsonschema_module.SchemaError as exc:
                report.fail("PAPP-SCHEMA-001", f"schemas/{name}", f"invalid Draft 2020-12 schema: {exc.message}")

    instance_paths = sorted((root / "examples").rglob("*.json"))
    instance_paths.extend(sorted((root / "records").rglob("*.json")))
    paper_manifest = root / "paper" / "paper_package_manifest.json"
    if paper_manifest.is_file():
        instance_paths.append(paper_manifest)

    instances: list[tuple[Path, dict[str, Any]]] = []
    for path in instance_paths:
        try:
            data = load_json(path)
        except (OSError, json.JSONDecodeError) as exc:
            report.fail("PAPP-JSON-001", rel(path, root), f"cannot read JSON instance: {exc}")
            continue
        if not isinstance(data, dict):
            report.fail("PAPP-JSON-001", rel(path, root), "JSON instance must be an object")
            continue
        instances.append((path, data))
        schema_name = RECORD_SCHEMA_MAP.get(str(data.get("record_type"))) or SCHEMA_MAP.get(path.name)
        schema = schemas.get(schema_name or "")
        if schema is None:
            report.fail("PAPP-SCHEMA-001", rel(path, root), f"no declared schema mapping for {path.name}")
            continue
        if jsonschema_module is None:
            fallback_validate(path, data, schema, root, report)
        else:
            validator = jsonschema_module.Draft202012Validator(
                schema,
                format_checker=jsonschema_module.FormatChecker(),
            )
            for error in sorted(validator.iter_errors(data), key=lambda item: list(item.absolute_path)):
                locator = "/".join(str(part) for part in error.absolute_path)
                suffix = f" at {locator}" if locator else ""
                report.fail("PAPP-SCHEMA-001", rel(path, root), f"{error.message}{suffix}")

    report.instance_count = len(instances)
    return instances


def _declare(index: dict[str, set[str]], identifier: Any, path_label: str) -> None:
    if isinstance(identifier, str) and identifier:
        index.setdefault(identifier, set()).add(path_label)


def _dict_rows(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        return []
    return [row for row in value if isinstance(row, dict)]


def _strings(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _validate_review_check_coverage(
    checks: list[dict[str, Any]],
    report: ValidationReport,
    label: str,
    code: str,
) -> None:
    """Require the normative RT-1..RT-18 catalog exactly once."""

    required = set(REQUIRED_REVIEW_CHECK_IDS)
    observed = [row.get("check_id") for row in checks]
    missing = [
        check_id
        for check_id in REQUIRED_REVIEW_CHECK_IDS
        if check_id not in observed
    ]
    duplicates = [
        check_id
        for check_id in REQUIRED_REVIEW_CHECK_IDS
        if observed.count(check_id) > 1
    ]
    unexpected = sorted(
        {repr(check_id) for check_id in observed if check_id not in required}
    )
    if (
        missing
        or duplicates
        or unexpected
        or len(observed) != len(REQUIRED_REVIEW_CHECK_IDS)
    ):
        report.fail(
            code,
            label,
            "review checks must cover exactly RT-1..RT-18 once "
            f"(missing={missing}, duplicates={duplicates}, unexpected={unexpected})",
        )


def _project_id(data: dict[str, Any]) -> str | None:
    value = data.get("project_id")
    if isinstance(value, str) and value:
        return value
    if data.get("record_type") == "problem_intake":
        value = data.get("problem_id")
        return value if isinstance(value, str) and value else None
    return None


def build_record_index(
    instances: list[tuple[Path, dict[str, Any]]],
    root: Path,
    report: ValidationReport,
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    index: dict[str, set[str]] = {}
    projects: dict[str, set[str]] = {}
    for path, data in instances:
        label = rel(path, root)
        project = _project_id(data)

        def declare(identifier: Any, declaration_label: str = label) -> None:
            _declare(index, identifier, declaration_label)
            if isinstance(identifier, str) and identifier and project is not None:
                projects.setdefault(identifier, set()).add(project)

        for key in [
            "record_id",
            "problem_id",
            "source_lock_id",
            "red_team_report_id",
            "review_id",
            "review_receipt_id",
            "capability_id",
        ]:
            declare(data.get(key))
        authority = data.get("authority")
        if isinstance(authority, dict):
            declare(authority.get("authority_id"))
        for row in _dict_rows(data.get("routes")):
            declare(row.get("route_id"))
        for row in _dict_rows(data.get("experiments")):
            declare(row.get("experiment_id"))
        for row in _dict_rows(data.get("claims")):
            declare(row.get("claim_id"))
            declare(row.get("statement_id"))
            scope = row.get("scope")
            if isinstance(scope, dict):
                declare(scope.get("version"))
        chain = data.get("provenance_chain")
        if isinstance(chain, dict):
            declare(chain.get("source_id"))
        for row in _dict_rows(data.get("artifacts")):
            artifact_label = label
            raw_path = row.get("path")
            if isinstance(raw_path, str):
                target = safe_relative_path(root, raw_path)
                if target is not None:
                    artifact_label = rel(target, root)
            declare(row.get("artifact_id"), artifact_label)
        for row in _dict_rows(data.get("distribution_contract")):
            declare(row.get("relation_id"))
        checksum_relation = data.get("checksum_relation")
        if isinstance(checksum_relation, dict):
            raw_path = checksum_relation.get("path")
            declaration_label = label
            if isinstance(raw_path, str):
                target = safe_relative_path(root, raw_path)
                if target is not None:
                    declaration_label = rel(target, root)
            declare(checksum_relation.get("artifact_id"), declaration_label)

    for identifier, paths in sorted(index.items()):
        if len(paths) > 1:
            report.fail("PAPP-REFERENCE-001", ", ".join(sorted(paths)), f"duplicate declared record ID: {identifier}")
    return index, projects


def _resolved(index: dict[str, set[str]], identifier: Any) -> bool:
    return isinstance(identifier, str) and bool(identifier) and identifier in index


def _check_reference(
    report: ValidationReport,
    label: str,
    index: dict[str, set[str]],
    projects: dict[str, set[str]],
    identifier: Any,
    project_id: str | None,
    field: str,
    *,
    external: bool = False,
) -> bool:
    if not _resolved(index, identifier):
        report.fail("PAPP-REFERENCE-001", label, f"unresolved {field}: {identifier!r}")
        return False
    if not external and project_id is not None and project_id not in projects.get(str(identifier), set()):
        report.fail(
            "PAPP-REFERENCE-001",
            label,
            f"cross-project {field}: {identifier!r} is not declared in project {project_id!r}",
        )
        return False
    return True


def validate_cross_records(instances: list[tuple[Path, dict[str, Any]]], root: Path, report: ValidationReport) -> None:
    index, projects = build_record_index(instances, root, report)
    claims: dict[str, tuple[Path, dict[str, Any], dict[str, Any]]] = {}
    receipts: dict[str, tuple[Path, dict[str, Any]]] = {}
    boundaries: dict[str, tuple[Path, dict[str, Any]]] = {}

    for path, data in instances:
        for row in _dict_rows(data.get("claims")):
            if isinstance(row.get("claim_id"), str):
                claims[row["claim_id"]] = (path, data, row)
        if data.get("record_type") == "review_receipt" and isinstance(data.get("review_id"), str):
            receipts[data["review_id"]] = (path, data)
        if data.get("record_type") == "public_claim_boundary" and isinstance(data.get("record_id"), str):
            boundaries[data["record_id"]] = (path, data)

    for path, data in instances:
        label = rel(path, root)
        record_type = data.get("record_type")
        project = _project_id(data)

        if record_type == "problem_intake":
            authority = data.get("authority")
            if isinstance(authority, dict):
                authority_ref = authority.get("authority_ref")
                if authority_ref is not None:
                    _check_reference(report, label, index, projects, authority_ref, project, "authority.authority_ref")
            if project == TARGET_PROJECT:
                for artifact_path in _strings(data.get("expected_artifacts")):
                    target = safe_relative_path(root, artifact_path)
                    if target is None or not target.is_file():
                        report.fail("PAPP-REFERENCE-001", label, f"unsafe or missing candidate expected_artifact: {artifact_path!r}")

        if record_type == "source_lock":
            locator = data.get("source_locator", {})
            if isinstance(locator, dict) and locator.get("digest_subject") == "source_statement_utf8":
                if locator.get("digest") != sha256_text(str(data.get("source_statement", ""))):
                    report.fail("PAPP-INTEGRITY-001", label, "source_statement digest mismatch")
            if isinstance(locator, dict) and locator.get("digest_subject") == "external_artifact":
                target = safe_relative_path(root, str(locator.get("locator")))
                if target is None or not target.is_file():
                    report.fail("PAPP-REFERENCE-001", label, "external-artifact source locator is unsafe or missing")
                elif locator.get("digest_algorithm") != "sha256" or locator.get("digest") != sha256(target):
                    report.fail("PAPP-INTEGRITY-001", label, "external-artifact source digest mismatch")
            chain = data.get("provenance_chain", {})
            if isinstance(chain, dict):
                for key in ["source_id", "work_id", "production_id", "artifact_id", "statement_id", "applicability_id", "claim_id"]:
                    _check_reference(report, label, index, projects, chain.get(key), project, f"provenance_chain.{key}")
                claim_id = chain.get("claim_id")
                claim_entry = claims.get(claim_id)
                if claim_entry is not None:
                    _claim_path, claim_ledger, claim = claim_entry
                    if _project_id(claim_ledger) != project:
                        report.fail("PAPP-REFERENCE-001", label, "provenance claim resolves outside the source-lock project")
                    if claim.get("statement_id") != chain.get("statement_id"):
                        report.fail("PAPP-REFERENCE-001", label, "provenance statement_id does not match the governed claim")
                    scope = claim.get("scope")
                    if not isinstance(scope, dict) or scope.get("version") != chain.get("applicability_id"):
                        report.fail("PAPP-REFERENCE-001", label, "provenance applicability_id does not match claim scope.version")
            for relation in _dict_rows(data.get("relations")):
                _check_reference(
                    report,
                    label,
                    index,
                    projects,
                    relation.get("target_id"),
                    project,
                    "source relation target",
                    external=relation.get("relation_type") == "external",
                )

        if record_type == "route_plan":
            for route in _dict_rows(data.get("routes")):
                for dependency in _strings(route.get("dependencies")):
                    _check_reference(report, label, index, projects, dependency, project, "route dependency")
                reopen = route.get("human_reopen")
                if isinstance(reopen, dict) and reopen.get("authority_ref") is not None:
                    _check_reference(report, label, index, projects, reopen.get("authority_ref"), project, "human_reopen.authority_ref")

        if record_type == "experiment_ledger":
            for row in _dict_rows(data.get("experiments")):
                _check_reference(report, label, index, projects, row.get("route_id"), project, "route_id")
                for claim_id in _strings(row.get("claim_ids")):
                    _check_reference(report, label, index, projects, claim_id, project, "experiment claim_id")
                if project == TARGET_PROJECT:
                    for artifact_path in _strings(row.get("input_artifacts")) + _strings(row.get("output_artifacts")):
                        target = safe_relative_path(root, artifact_path)
                        if target is None or not target.is_file():
                            report.fail("PAPP-REFERENCE-001", label, f"unsafe or missing candidate experiment artifact: {artifact_path!r}")

        if record_type == "claim_ledger":
            for claim in _dict_rows(data.get("claims")):
                claim_id = claim.get("claim_id")
                claim_level = claim.get("claim_level")
                claim_ceiling = claim.get("claim_ceiling")
                support_ceiling = claim.get("support_ceiling")
                if claim_level in POSITIVE_CLAIM_RANK:
                    for field, ceiling in [("claim_ceiling", claim_ceiling), ("support_ceiling", support_ceiling)]:
                        if ceiling not in POSITIVE_CLAIM_RANK:
                            report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: positive claim requires a positive {field}")
                        elif POSITIVE_CLAIM_RANK[claim_level] > POSITIVE_CLAIM_RANK[ceiling]:
                            report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: claim_level exceeds {field}")
                if claim_level == "CLB_blocked" and claim.get("status") != "blocked":
                    report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: CLB requires status=blocked")
                if claim_level in {"CLB_blocked", "CLO_obligation", "CLW_watch"} and claim.get("status") == "promoted":
                    report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: {claim_level} cannot be promoted")
                if claim.get("knowledge_status") in {"known_unsupported", "unknown", "not_applicable"} and claim.get("status") == "promoted":
                    report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: non-supported knowledge status cannot be promoted")
                if claim.get("knowledge_status") == "known_supported" and not _dict_rows(claim.get("support_refs")):
                    report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: known_supported requires at least one support_ref")
                if claim.get("knowledge_status") == "known_supported" and claim_level in POSITIVE_CLAIM_RANK:
                    positive_support_ranks = [
                        POSITIVE_CLAIM_RANK[support.get("support_ceiling")]
                        for support in _dict_rows(claim.get("support_refs"))
                        if support.get("relation") in {"supports", "imports", "executes"}
                        and support.get("support_ceiling") in POSITIVE_CLAIM_RANK
                    ]
                    if not positive_support_ranks or max(positive_support_ranks) < POSITIVE_CLAIM_RANK[claim_level]:
                        report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: no epistemically positive support_ref reaches claim_level")
                    if support_ceiling in POSITIVE_CLAIM_RANK and positive_support_ranks and POSITIVE_CLAIM_RANK[support_ceiling] > max(positive_support_ranks):
                        report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: top-level support_ceiling exceeds every positive support_ref")
                source_ref = claim.get("source_lock_id")
                if source_ref is not None:
                    _check_reference(report, label, index, projects, source_ref, project, f"{claim_id} source_lock_id")
                for support in _dict_rows(claim.get("support_refs")):
                    _check_reference(
                        report,
                        label,
                        index,
                        projects,
                        support.get("record_id"),
                        project,
                        f"{claim_id} support_ref",
                        external=support.get("relation") == "imports",
                    )
                for dependency in _strings(claim.get("dependencies")):
                    _check_reference(report, label, index, projects, dependency, project, f"{claim_id} dependency")
                evidence = claim.get("evidence")
                if isinstance(evidence, dict):
                    for evidence_key, evidence_id in evidence.items():
                        if str(evidence_key).endswith("_id"):
                            _check_reference(report, label, index, projects, evidence_id, project, f"{claim_id} evidence.{evidence_key}")
                authority_ref = claim.get("authority_ref")
                if authority_ref is not None:
                    _check_reference(report, label, index, projects, authority_ref, project, f"{claim_id} authority_ref")
                for review_ref in _strings(claim.get("review_refs")):
                    _check_reference(report, label, index, projects, review_ref, project, f"{claim_id} review_ref")
                    receipt_entry = receipts.get(review_ref)
                    if receipt_entry is None:
                        continue
                    receipt_path, receipt = receipt_entry
                    if claim_id not in receipt.get("claim_ids", []):
                        report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: review receipt does not govern this claim")
                    subject_locators = {row.get("locator") for row in _dict_rows(receipt.get("subject_refs"))}
                    if label not in subject_locators:
                        report.fail("PAPP-REFERENCE-001", label, f"{claim_id}: review receipt does not bind the exact claim-ledger bytes")
                    if receipt_path == path:
                        report.fail("PAPP-REFERENCE-001", label, "claim ledger cannot be its own review receipt")

        if record_type == "review_receipt":
            identities = {data.get("record_id"), data.get("review_id"), data.get("review_receipt_id")}
            if len(identities) != 1:
                report.fail("PAPP-IDENTITY-001", label, "record_id, review_id, and review_receipt_id must be identical")
            subject_refs = _dict_rows(data.get("subject_refs"))
            try:
                if subject_refs != canonical_subject_refs(subject_refs):
                    report.fail("PAPP-INTEGRITY-001", label, "subject_refs must use global POSIX UTF-8 bytewise locator order")
            except ValueError as exc:
                report.fail("PAPP-INTEGRITY-001", label, f"invalid canonical subject locator set: {exc}")
            subject_ids = [row.get("record_id") for row in subject_refs]
            manifest = data.get("subject_manifest", {})
            if not isinstance(manifest, dict) or manifest.get("member_record_ids") != subject_ids:
                report.fail("PAPP-INTEGRITY-001", label, "subject_manifest.member_record_ids must exactly match subject_refs order")
            else:
                if manifest.get("canonicalization") != SUBJECT_CANONICALIZATION:
                    report.fail("PAPP-INTEGRITY-001", label, "subject_manifest canonicalization mismatch")
                try:
                    if manifest.get("digest") != canonical_subject_digest(subject_refs):
                        report.fail("PAPP-INTEGRITY-001", label, "canonical subject_manifest digest mismatch")
                except ValueError as exc:
                    report.fail("PAPP-INTEGRITY-001", label, f"cannot canonicalize subject manifest: {exc}")
            for subject in subject_refs:
                if not isinstance(subject, dict):
                    continue
                subject_id = subject.get("record_id")
                locator = subject.get("locator")
                target = safe_relative_path(root, str(locator))
                _check_reference(report, label, index, projects, subject_id, project, "review subject record_id")
                if target is None or not target.is_file():
                    report.fail("PAPP-REFERENCE-001", label, f"unsafe or missing review subject locator: {locator!r}")
                elif subject.get("digest") != sha256(target):
                    report.fail("PAPP-INTEGRITY-001", label, f"review subject digest mismatch: {locator}")
                elif subject_id in index and rel(target, root) not in index[subject_id]:
                    report.fail("PAPP-REFERENCE-001", label, f"subject record_id does not identify locator bytes: {subject_id}")
            checks = _dict_rows(data.get("checks"))
            _validate_review_check_coverage(
                checks,
                report,
                label,
                "PAPP-REFERENCE-001",
            )
            verdict = data.get("verdict", {})
            verdict_value = verdict.get("value") if isinstance(verdict, dict) else None
            if verdict_value == "pass":
                invalid_outcomes = sorted(
                    {
                        str(row.get("outcome"))
                        for row in checks
                        if row.get("outcome") not in {"pass", "not_applicable"}
                    }
                )
                if invalid_outcomes:
                    report.fail(
                        "PAPP-REFERENCE-001",
                        label,
                        "pass verdict is incompatible with a failed check or warning; "
                        "outcomes outside "
                        f"pass/not_applicable: {invalid_outcomes}",
                    )
                if any(row.get("disposition") != "closed" for row in _dict_rows(data.get("findings"))):
                    report.fail("PAPP-REFERENCE-001", label, "pass verdict is incompatible with any non-closed finding")
            reviewer = data.get("reviewer")
            if isinstance(reviewer, dict) and reviewer.get("authority_ref") is not None:
                _check_reference(report, label, index, projects, reviewer.get("authority_ref"), project, "reviewer.authority_ref")

        if record_type == "red_team_report":
            boundary = data.get("authority_boundary", {})
            if isinstance(boundary, dict) and boundary.get("report_is_advisory") is True:
                if boundary.get("release_authority") != "not_granted":
                    report.fail("PAPP-REFERENCE-001", label, "advisory report must leave release authority not_granted")
                if data.get("promotion_allowed") is not False:
                    report.fail("PAPP-REFERENCE-001", label, "advisory report cannot grant promotion")
            blocking_finding = any(
                row.get("status") == "fail" or row.get("severity") == "critical"
                for row in _dict_rows(data.get("tests"))
            )
            unresolved_receipt = False
            for claim_id in _strings(data.get("claim_ids_checked")):
                if not _check_reference(report, label, index, projects, claim_id, project, "red-team claim_id"):
                    unresolved_receipt = True
            for review_ref in _strings(data.get("review_receipt_refs")):
                _check_reference(report, label, index, projects, review_ref, project, "red-team review receipt")
                entry = receipts.get(review_ref)
                if entry is None:
                    unresolved_receipt = True
                else:
                    verdict = entry[1].get("verdict", {})
                    if not isinstance(verdict, dict) or verdict.get("value") not in {"pass", "pass_with_actions"}:
                        unresolved_receipt = True
            if (blocking_finding or unresolved_receipt) and data.get("blocked_publication") is False:
                report.fail("PAPP-REFERENCE-001", label, "blocked_publication=false is incompatible with critical/failing/unresolved review evidence")

        if record_type == "public_claim_boundary":
            for claim_id in _strings(data.get("claim_ids")):
                _check_reference(report, label, index, projects, claim_id, project, "public-boundary claim_id")

        if record_type == "agent_exposure":
            _check_reference(report, label, index, projects, data.get("work_id"), project, "agent-exposure work_id")
            for production_id in _strings(data.get("production_ids")):
                _check_reference(report, label, index, projects, production_id, project, "agent-exposure production_id")
            for claim_id in _strings(data.get("claim_ids")):
                _check_reference(report, label, index, projects, claim_id, project, "agent-exposure claim_id")
            boundary = data.get("authority_boundary", {})
            if not isinstance(boundary, dict) or boundary.get("release_authority") != "not_granted":
                report.fail("PAPP-REFERENCE-001", label, "agent exposure must leave release authority not_granted")

        if record_type == "paper_package_manifest":
            profile_rows = data.get("profile_applicability", [])
            if data.get("method_version") == TARGET_VERSION:
                observed_profiles = [row.get("profile_id") for row in profile_rows if isinstance(row, dict)]
                if observed_profiles != PROFILE_IDS or len(set(observed_profiles)) != len(PROFILE_IDS):
                    report.fail("PAPP-IDENTITY-001", label, "profile_applicability must enumerate the canonical profile catalog exactly once and in order")
            is_candidate = project == TARGET_PROJECT
            artifact_paths: set[str] = set()
            artifact_claim_ids: dict[str, set[str]] = {}
            artifact_rows = _dict_rows(data.get("artifacts"))
            for artifact in artifact_rows:
                raw = artifact.get("path")
                target = safe_relative_path(root, str(raw))
                if target is None or not target.is_file():
                    report.fail("PAPP-REFERENCE-001", label, f"unsafe or missing manifest artifact path: {raw!r}")
                    continue
                artifact_paths.add(str(raw))
                artifact_claim_ids[str(raw)] = set(_strings(artifact.get("claim_ids")))
                expected_digest = artifact.get("sha256")
                if expected_digest is not None and expected_digest != sha256(target):
                    report.fail("PAPP-INTEGRITY-001", label, f"artifact digest mismatch: {raw}")
                source_ref = artifact.get("source_ref")
                if source_ref is not None:
                    _check_reference(report, label, index, projects, source_ref, project, "manifest artifact source_ref")

            review_contract_subjects = set(artifact_paths)
            candidate_claim_ids: set[str] = set()
            candidate_nonclaim_ids: set[str] = set()
            candidate_boundary_claim_ids: set[str] = set()
            candidate_boundary_nonclaim_ids: set[str] = set()
            if is_candidate:
                payload_paths = set(discover_payload_paths(root))
                if len(artifact_rows) != len(artifact_paths):
                    report.fail("PAPP-INVENTORY-001", label, "candidate manifest contains duplicate artifact paths")
                if artifact_paths != payload_paths:
                    report.fail(
                        "PAPP-INVENTORY-001",
                        label,
                        f"candidate artifact set must exactly equal the discovered payload; missing={sorted(payload_paths - artifact_paths)}, stale={sorted(artifact_paths - payload_paths)}",
                    )

                scope = data.get("inventory_scope", {})
                if not isinstance(scope, dict):
                    report.fail("PAPP-INVENTORY-001", label, "candidate inventory_scope must be an object")
                else:
                    if set(_strings(scope.get("control_paths"))) != CONTROL_PATHS:
                        report.fail("PAPP-INVENTORY-001", label, f"control_paths must be exactly {sorted(CONTROL_PATHS)}")
                    if scope.get("payload_count") != len(payload_paths):
                        report.fail("PAPP-INVENTORY-001", label, "inventory_scope.payload_count does not equal the discovered payload denominator")

                review_contract_subjects = payload_paths | CONTROL_PATHS
                review_contract = data.get("review_subject_contract", {})
                if not isinstance(review_contract, dict):
                    report.fail("PAPP-INTEGRITY-001", label, "candidate review_subject_contract must be an object")
                else:
                    declared_review_subjects = set(_strings(review_contract.get("subject_paths")))
                    if declared_review_subjects != review_contract_subjects:
                        report.fail("PAPP-INTEGRITY-001", label, "review_subject_contract must exactly cover payload, manifest, and checksum control file")
                    if review_contract.get("subject_count") != len(review_contract_subjects):
                        report.fail("PAPP-INTEGRITY-001", label, "review_subject_contract.subject_count mismatch")
                    if review_contract.get("canonicalization") != SUBJECT_CANONICALIZATION:
                        report.fail("PAPP-INTEGRITY-001", label, "review-subject canonicalization mismatch")
                report.review_subject_count = len(review_contract_subjects)

                checksum_relation = data.get("checksum_relation", {})
                expected_checksum_relation = {
                    "artifact_id": CHECKSUM_ARTIFACT_ID,
                    "path": CHECKSUM_PATH,
                    "algorithm": "sha256",
                    "coverage": "payload_plus_manifest_excluding_checksum_self",
                    "manifest_path": MANIFEST_PATH,
                }
                if not isinstance(checksum_relation, dict) or any(
                    checksum_relation.get(key) != value for key, value in expected_checksum_relation.items()
                ):
                    report.fail("PAPP-INTEGRITY-001", label, "checksum relation does not implement the declared non-circular custody equation")

                candidate_instances = [
                    (candidate_path, candidate_data)
                    for candidate_path, candidate_data in instances
                    if _project_id(candidate_data) == TARGET_PROJECT
                ]
                by_type: dict[str, list[tuple[Path, dict[str, Any]]]] = {}
                for candidate_path, candidate_data in candidate_instances:
                    by_type.setdefault(str(candidate_data.get("record_type")), []).append((candidate_path, candidate_data))
                required_singletons = {
                    "problem_intake",
                    "route_plan",
                    "experiment_ledger",
                    "claim_ledger",
                    "public_claim_boundary",
                    "software_capability",
                    "agent_exposure",
                    "paper_package_manifest",
                }
                for required_type in sorted(required_singletons):
                    if len(by_type.get(required_type, [])) != 1:
                        report.fail("PAPP-REFERENCE-001", label, f"candidate requires exactly one {required_type} record")
                if len(by_type.get("source_lock", [])) < 1:
                    report.fail("PAPP-REFERENCE-001", label, "candidate requires at least one source_lock record")

                ledger_rows = by_type.get("claim_ledger", [])
                boundary_rows = by_type.get("public_claim_boundary", [])
                capability_rows = by_type.get("software_capability", [])
                exposure_rows = by_type.get("agent_exposure", [])
                if ledger_rows:
                    ledger = ledger_rows[0][1]
                    candidate_claim_ids = {
                        row.get("claim_id") for row in _dict_rows(ledger.get("claims")) if isinstance(row.get("claim_id"), str)
                    }
                    candidate_nonclaim_ids = {
                        row.get("nonclaim_id") for row in _dict_rows(ledger.get("nonclaims")) if isinstance(row.get("nonclaim_id"), str)
                    }
                if boundary_rows:
                    candidate_boundary_claim_ids = set(_strings(boundary_rows[0][1].get("claim_ids")))
                    candidate_boundary_nonclaim_ids = set(_strings(boundary_rows[0][1].get("nonclaim_ids")))
                governed_claim_ids = set(_strings(data.get("governed_claim_ids")))
                artifact_claim_union = set().union(*artifact_claim_ids.values()) if artifact_claim_ids else set()
                claim_surfaces = {
                    "manifest governed_claim_ids": governed_claim_ids,
                    "candidate claim ledger": candidate_claim_ids,
                    "artifact claim union": artifact_claim_union,
                    "public boundary": candidate_boundary_claim_ids,
                }
                for surface, observed in claim_surfaces.items():
                    if observed != GOVERNED_CLAIM_IDS:
                        report.fail("PAPP-REFERENCE-001", label, f"{surface} must exactly equal the non-vacuous governed claim set")
                if not candidate_nonclaim_ids or candidate_nonclaim_ids != candidate_boundary_nonclaim_ids:
                    report.fail("PAPP-REFERENCE-001", label, "claim-ledger and public-boundary nonclaim IDs must be non-empty and exactly equal")

                expected_active = {"core", "source_provenance", "agent_exposure", "software_capability", "public_release"}
                claim_levels = {
                    row.get("claim_level")
                    for _ledger_path, ledger in ledger_rows
                    for row in _dict_rows(ledger.get("claims"))
                }
                evidence_classes = {
                    row.get("evidence_class")
                    for _experiment_path, ledger in by_type.get("experiment_ledger", [])
                    for row in _dict_rows(ledger.get("experiments"))
                }
                route_rows = [
                    row
                    for _route_path, plan in by_type.get("route_plan", [])
                    for row in _dict_rows(plan.get("routes"))
                ]
                if "CL2_finite_replay" in claim_levels or "finite_replay" in evidence_classes:
                    expected_active.add("replay")
                if "CL3_certified_finite_result" in claim_levels or "certified_finite_result" in evidence_classes:
                    expected_active.update({"replay", "certificate"})
                if "CL4_theorem_import" in claim_levels or "theorem_import" in evidence_classes:
                    expected_active.add("theorem_import")
                if "CL6_formal_proof" in claim_levels or "formal_proof" in evidence_classes:
                    expected_active.add("formal_proof")
                if "CLN_bounded_negative" in claim_levels or any(
                    row.get("status") in {"abandoned", "blocked"} or row.get("terminal_state") == "closed"
                    for row in route_rows
                ):
                    expected_active.add("negative_route")

                required_profile_refs = {
                    "core": {"records/method_reference/claim_ledger.json", "records/method_reference/public_claim_boundary.json"},
                    "source_provenance": {rel(path, root) for path, _row in by_type.get("source_lock", [])},
                    "agent_exposure": {rel(path, root) for path, _row in exposure_rows},
                    "software_capability": {rel(path, root) for path, _row in capability_rows},
                    "public_release": {MANIFEST_PATH, "records/method_reference/public_claim_boundary.json"},
                }
                profile_by_id = {row.get("profile_id"): row for row in _dict_rows(profile_rows)}
                for profile_id in PROFILE_IDS:
                    row = profile_by_id.get(profile_id, {})
                    expected_state = "active" if profile_id in expected_active else "not_applicable"
                    if row.get("state") != expected_state:
                        report.fail("PAPP-PROFILE-001", label, f"{profile_id} must be {expected_state} for the machine-observed candidate features")
                    trigger_refs = set(_strings(row.get("trigger_refs")))
                    if expected_state == "not_applicable" and trigger_refs:
                        report.fail("PAPP-PROFILE-001", label, f"{profile_id} not_applicable row must have no trigger_refs")
                    if expected_state == "active" and not trigger_refs:
                        report.fail("PAPP-PROFILE-001", label, f"{profile_id} active row requires evidence-bearing trigger_refs")
                    required_refs = required_profile_refs.get(profile_id, set())
                    if not required_refs.issubset(trigger_refs):
                        report.fail("PAPP-PROFILE-001", label, f"{profile_id} trigger_refs omit required evidence: {sorted(required_refs - trigger_refs)}")
                    for trigger_ref in trigger_refs:
                        target = safe_relative_path(root, trigger_ref)
                        if target is None or not target.is_file():
                            report.fail("PAPP-PROFILE-001", label, f"{profile_id} trigger_ref is unsafe or missing: {trigger_ref!r}")

                disclosure = data.get("production_disclosure", {})
                if not isinstance(disclosure, dict):
                    report.fail("PAPP-REFERENCE-001", label, "candidate production_disclosure must be an object")
                else:
                    exposure_path = str(disclosure.get("record_path"))
                    exposure_target = safe_relative_path(root, exposure_path)
                    if disclosure.get("agent_assisted") is not True or disclosure.get("independence_state") != "not_established":
                        report.fail("PAPP-REFERENCE-001", label, "candidate must disclose agent assistance without claiming independence")
                    if disclosure.get("record_ref") != "PMR-AGENT-001" or exposure_path != "records/method_reference/agent_exposure.json":
                        report.fail("PAPP-REFERENCE-001", label, "production disclosure must bind the canonical candidate exposure record")
                    if exposure_target is None or not exposure_target.is_file():
                        report.fail("PAPP-REFERENCE-001", label, "production disclosure record_path is unsafe or missing")
                    _check_reference(report, label, index, projects, disclosure.get("record_ref"), project, "production disclosure record_ref")
                if exposure_rows and set(_strings(exposure_rows[0][1].get("claim_ids"))) != GOVERNED_CLAIM_IDS:
                    report.fail("PAPP-REFERENCE-001", label, "agent exposure must cover every governed candidate claim")
                if capability_rows and set(_strings(capability_rows[0][1].get("claim_ids"))) != {"PMR-C002", "PMR-C003"}:
                    report.fail("PAPP-REFERENCE-001", label, "software capability must cover exactly the inventory and execution claims")

            candidate_distribution_exact = False
            for distribution_row in _dict_rows(data.get("distribution_contract")):
                subjects = set(_strings(distribution_row.get("subject_paths")))
                if not is_candidate and not subjects.issubset(artifact_paths):
                    report.fail("PAPP-REFERENCE-001", label, f"distribution subjects must be declared artifact paths: {sorted(subjects - artifact_paths)}")
                if is_candidate and subjects != review_contract_subjects:
                    report.fail("PAPP-REFERENCE-001", label, "candidate distribution subjects must exactly equal payload plus both control files")
                expected_contract = {
                    "subject_identity": "payload_manifest_checksum_content_addressed",
                    "review_receipt_location": "detached_external_record",
                    "owner_authority_location": "separate_external_owner_event",
                    "distribution_event_location": "external_git_history_or_distribution_receipt",
                }
                for field, expected_value in expected_contract.items():
                    if distribution_row.get(field) != expected_value:
                        report.fail("PAPP-REFERENCE-001", label, f"distribution contract {field} must be {expected_value!r}")
                if (
                    data.get("document_status") == TARGET_DOCUMENT_STATUS
                    and subjects == review_contract_subjects
                    and all(distribution_row.get(field) == value for field, value in expected_contract.items())
                ):
                    candidate_distribution_exact = True
                boundary_ref = distribution_row.get("boundary_ref")
                boundary_claim_ids: set[str] = set()
                if boundary_ref is not None:
                    _check_reference(report, label, index, projects, boundary_ref, project, "distribution boundary_ref")
                    boundary_entry = boundaries.get(boundary_ref)
                    if boundary_entry is not None:
                        boundary_claim_ids.update(_strings(boundary_entry[1].get("claim_ids")))
                if is_candidate and boundary_ref != "PMR-BOUNDARY-001":
                    report.fail("PAPP-REFERENCE-001", label, "candidate distribution contract must bind PMR-BOUNDARY-001")
                subject_claim_ids = set().union(*(artifact_claim_ids.get(subject, set()) for subject in subjects)) if subjects else set()
                if not subject_claim_ids.issubset(boundary_claim_ids):
                    report.fail("PAPP-REFERENCE-001", label, f"subject artifact claims missing from public boundary: {sorted(subject_claim_ids - boundary_claim_ids)}")
            if is_candidate and data.get("document_status") == TARGET_DOCUMENT_STATUS and not candidate_distribution_exact:
                report.fail("PAPP-REFERENCE-001", label, "versioned candidate requires an invariant distribution contract over the exact review subject")

        if record_type == "software_capability":
            component = data.get("component", {})
            if isinstance(component, dict):
                if component.get("digest") != data.get("content_digest"):
                    report.fail("PAPP-INTEGRITY-001", label, "component.digest and content_digest must be identical")
                target = safe_relative_path(root, str(component.get("entry_point")))
                if target is None or not target.is_file():
                    report.fail("PAPP-REFERENCE-001", label, "software component entry_point is unsafe or missing")
                elif component.get("digest") != sha256(target):
                    report.fail("PAPP-INTEGRITY-001", label, "software component digest mismatch")
            binding = data.get("execution_binding")
            readiness = data.get("readiness", {})
            if isinstance(readiness, dict) and readiness.get("label") in {"replay_available", "verified_in_declared_environment"}:
                if not isinstance(binding, dict) or binding.get("command") != "python -B scripts/validate_methodology.py":
                    report.fail("PAPP-REFERENCE-001", label, "replay-capable validator must bind the exact declared command")
                else:
                    for evidence in _dict_rows(binding.get("evidence_refs")):
                        target = safe_relative_path(root, str(evidence.get("locator")))
                        if target is None or not target.is_file():
                            report.fail("PAPP-REFERENCE-001", label, f"unsafe or missing capability evidence: {evidence.get('locator')!r}")
                        elif evidence.get("digest") != sha256(target):
                            report.fail("PAPP-INTEGRITY-001", label, f"capability evidence digest mismatch: {evidence.get('locator')}")
            if isinstance(readiness, dict) and readiness.get("authority_ref") is not None:
                _check_reference(report, label, index, projects, readiness.get("authority_ref"), project, "capability readiness authority_ref")
            for verification_ref in _strings(data.get("verification_refs")):
                target = safe_relative_path(root, verification_ref)
                if target is None or not target.is_file():
                    report.fail("PAPP-REFERENCE-001", label, f"unsafe or missing capability verification_ref: {verification_ref!r}")
            for claim_id in _strings(data.get("claim_ids")):
                _check_reference(report, label, index, projects, claim_id, project, "software-capability claim_id")


def validate_paper_integrity(root: Path, report: ValidationReport) -> None:
    manifest_path = root / MANIFEST_PATH
    sums_path = root / CHECKSUM_PATH
    try:
        manifest = load_json(manifest_path)
    except (OSError, json.JSONDecodeError) as exc:
        report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), f"cannot read paper manifest: {exc}")
        return

    payload_paths = discover_payload_paths(root)
    artifacts = _dict_rows(manifest.get("artifacts"))
    report.manifest_artifact_count = len(artifacts)
    artifact_paths = [row.get("path") for row in artifacts if isinstance(row.get("path"), str)]
    if artifact_paths != payload_paths:
        report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), "manifest artifact order/content must exactly equal the deterministic public payload inventory")
    for artifact in artifacts:
        raw = artifact.get("path")
        target = safe_relative_path(root, str(raw))
        if target is None or not target.is_file():
            report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), f"unsafe or missing artifact: {raw!r}")
            continue
        expected = artifact.get("sha256")
        if manifest.get("method_version") == TARGET_VERSION and expected is None:
            report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), f"candidate manifest artifact lacks sha256: {raw}")
        elif expected is not None and expected != sha256(target):
            report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), f"artifact sha256 mismatch: {raw}")

    observed: dict[str, str] = {}
    try:
        lines = sums_path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        report.fail("PAPP-INTEGRITY-001", rel(sums_path, root), f"cannot read checksum file: {exc}")
        return
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if match is None:
            report.fail("PAPP-INTEGRITY-001", rel(sums_path, root), f"malformed checksum row: {line}")
            continue
        digest, name = match.groups()
        if name in observed:
            report.fail("PAPP-INTEGRITY-001", rel(sums_path, root), f"duplicate checksum path: {name}")
            continue
        observed[name] = digest

    expected_names = posix_sorted(payload_paths + [MANIFEST_PATH])
    if list(observed) != expected_names:
        report.fail(
            "PAPP-INTEGRITY-001",
            rel(sums_path, root),
            f"checksum members/order must exactly equal payload plus manifest; observed={list(observed)}",
        )
    for name, expected in observed.items():
        target = safe_relative_path(root, name)
        if target is None or not target.is_file():
            report.fail("PAPP-INTEGRITY-001", rel(sums_path, root), f"unsafe or missing checksum target: {name}")
        elif sha256(target) != expected:
            report.fail("PAPP-INTEGRITY-001", rel(sums_path, root), f"checksum mismatch: {name}")
    report.checksum_count = len(observed)

    review_subjects = posix_sorted(payload_paths + [MANIFEST_PATH, CHECKSUM_PATH])
    contract = manifest.get("review_subject_contract", {})
    if not isinstance(contract, dict):
        report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), "missing review_subject_contract")
    else:
        if contract.get("subject_paths") != review_subjects:
            report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), "review subject order/content must exactly equal payload plus manifest and checksum")
        if contract.get("subject_count") != len(review_subjects):
            report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), "review subject count mismatch")
        if contract.get("canonicalization") != SUBJECT_CANONICALIZATION:
            report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), "review subject canonicalization mismatch")
    checksum_relation = manifest.get("checksum_relation", {})
    if not isinstance(checksum_relation, dict) or checksum_relation.get("ordering") != PATH_ORDERING:
        report.fail("PAPP-INTEGRITY-001", rel(manifest_path, root), "checksum ordering contract mismatch")
    report.review_subject_count = len(review_subjects)


def _outside_root(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return True
    return False


def _validate_external_schema(
    root: Path,
    path: Path,
    data: dict[str, Any],
    schema_name: str,
    report: ValidationReport,
) -> None:
    label = f"external:{path.name}"
    try:
        import jsonschema
    except ImportError:
        report.fail(
            "PAPP-SCHEMA-002",
            label,
            "jsonschema is required for external review-receipt conformance",
        )
        return
    try:
        schema = load_json(root / "schemas" / schema_name)
        validator = jsonschema.Draft202012Validator(
            schema,
            format_checker=jsonschema.FormatChecker(),
        )
        for error in sorted(
            validator.iter_errors(data), key=lambda item: list(item.absolute_path)
        ):
            locator = "/".join(str(part) for part in error.absolute_path)
            suffix = f" at {locator}" if locator else ""
            report.fail("PAPP-SCHEMA-001", label, f"{error.message}{suffix}")
    except (OSError, json.JSONDecodeError) as exc:
        report.fail(
            "PAPP-SCHEMA-001",
            label,
            f"cannot load external review schema: {exc}",
        )


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _reject_json_constant(raw: str) -> None:
    raise ValueError(f"non-finite JSON number is forbidden: {raw}")


def load_json_strict(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(
            handle,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_json_constant,
        )
    if not isinstance(data, dict):
        raise ValueError("top-level JSON value must be an object")
    return data


def _load_external(
    path: Path,
    expected_type: str,
    report: ValidationReport,
) -> dict[str, Any] | None:
    label = f"external:{path.name}"
    try:
        data = load_json_strict(path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        report.fail("PAPP-JSON-001", label, f"cannot read external control: {exc}")
        return None
    if data.get("record_type") != expected_type:
        report.fail(
            "PAPP-IDENTITY-001",
            label,
            f"expected record_type={expected_type}",
        )
    return data


def validate_external_review_receipt(
    root: Path,
    receipt_path: Path,
    report: ValidationReport,
) -> None:
    """Validate review coverage only; never infer owner approval or release."""

    root = root.resolve()
    receipt_path = receipt_path.resolve()
    label = f"external:{receipt_path.name}"
    initial_issue_count = len(report.issues)
    if not receipt_path.is_file():
        report.fail("PAPP-REVIEW-001", label, "external review receipt is missing")
        return
    if not _outside_root(receipt_path, root):
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "external review receipt must remain outside the reviewed candidate",
        )
        return

    receipt = _load_external(receipt_path, "review_receipt", report)
    if receipt is None:
        return
    _validate_external_schema(
        root,
        receipt_path,
        receipt,
        "review_receipt.schema.json",
        report,
    )

    try:
        manifest = load_json(root / MANIFEST_PATH)
    except (OSError, json.JSONDecodeError) as exc:
        report.fail(
            "PAPP-INTEGRITY-001",
            MANIFEST_PATH,
            f"cannot read candidate manifest: {exc}",
        )
        return
    payload_paths = discover_payload_paths(root)
    expected_locators = posix_sorted(
        payload_paths + [MANIFEST_PATH, CHECKSUM_PATH]
    )
    expected_locator_set = set(expected_locators)
    artifact_ids = {
        row.get("path"): row.get("artifact_id")
        for row in _dict_rows(manifest.get("artifacts"))
    }
    artifact_ids[MANIFEST_PATH] = manifest.get("record_id")
    artifact_ids[CHECKSUM_PATH] = CHECKSUM_ARTIFACT_ID
    expected_revision = canonical_candidate_revision(root)

    receipt_ids = {
        receipt.get("record_id"),
        receipt.get("review_id"),
        receipt.get("review_receipt_id"),
    }
    if len(receipt_ids) != 1:
        report.fail(
            "PAPP-IDENTITY-001",
            label,
            "receipt record_id, review_id, and review_receipt_id must be identical",
        )
    if receipt.get("project_id") != TARGET_PROJECT:
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "receipt project_id does not identify this candidate",
        )
    if receipt.get("lifecycle_status") != "active":
        report.fail(
            "PAPP-LIFECYCLE-001",
            label,
            "final review requires an active receipt",
        )

    subject_refs = _dict_rows(receipt.get("subject_refs"))
    observed_locators = [row.get("locator") for row in subject_refs]
    if observed_locators != expected_locators:
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "receipt subject_refs must exactly equal globally ordered P + M + S",
        )
    for row in subject_refs:
        locator = row.get("locator")
        if set(row) != set(SUBJECT_REF_KEYS):
            report.fail(
                "PAPP-IDENTITY-001",
                label,
                f"subject reference must contain exactly five canonical fields: {locator!r}",
            )
            continue
        if row.get("revision") != expected_revision:
            report.fail(
                "PAPP-IDENTITY-001",
                label,
                f"subject revision mismatch: {locator}",
            )
        if not isinstance(locator, str):
            continue
        target = safe_relative_path(root, locator)
        if target is None or not target.is_file():
            report.fail(
                "PAPP-REVIEW-001",
                label,
                f"unsafe or missing candidate subject: {locator!r}",
            )
            continue
        if row.get("record_id") != artifact_ids.get(locator):
            report.fail(
                "PAPP-IDENTITY-001",
                label,
                f"subject ID mismatch: {locator}",
            )
        if (
            row.get("digest_algorithm") != "sha256"
            or row.get("digest") != sha256(target)
        ):
            report.fail(
                "PAPP-REVIEW-001",
                label,
                f"subject digest mismatch: {locator}",
            )

    reviewer = receipt.get("reviewer", {})
    if not isinstance(reviewer, dict) or reviewer.get("authority") not in {
        "advisory_only",
        "claim_review_only",
    }:
        report.fail(
            "PAPP-AUTHORITY-001",
            label,
            "review receipts support advisory or claim-review roles only; owner-delegated authority requires a separate authority record and is not accepted here",
        )
    elif reviewer.get("authority_ref") is not None:
        report.fail(
            "PAPP-AUTHORITY-001",
            label,
            "review receipt authority_ref must be null because this record cannot carry or resolve owner authority",
        )

    checks = _dict_rows(receipt.get("checks"))
    _validate_review_check_coverage(
        checks,
        report,
        label,
        "PAPP-REVIEW-001",
    )
    for check in checks:
        check_id = check.get("check_id")
        evidence_refs = check.get("candidate_evidence_refs")
        if not isinstance(evidence_refs, list) or not evidence_refs:
            report.fail(
                "PAPP-REVIEW-001",
                label,
                f"check {check_id!r} must cite at least one exact candidate evidence locator",
            )
            continue
        for evidence_ref in evidence_refs:
            if not isinstance(evidence_ref, str) or evidence_ref not in expected_locator_set:
                report.fail(
                    "PAPP-REVIEW-001",
                    label,
                    f"check {check_id!r} has unresolved candidate evidence reference: {evidence_ref!r}",
                )

    subject_digest = ""
    receipt_manifest = receipt.get("subject_manifest", {})
    if not isinstance(receipt_manifest, dict):
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "receipt subject_manifest must be an object",
        )
    else:
        expected_ids = [artifact_ids.get(locator) for locator in expected_locators]
        if receipt_manifest.get("member_record_ids") != expected_ids:
            report.fail(
                "PAPP-REVIEW-001",
                label,
                "receipt member IDs do not match canonical order",
            )
        if receipt_manifest.get("canonicalization") != SUBJECT_CANONICALIZATION:
            report.fail(
                "PAPP-REVIEW-001",
                label,
                "receipt canonicalization version mismatch",
            )
        try:
            subject_digest = canonical_subject_digest(subject_refs)
            if receipt_manifest.get("digest") != subject_digest:
                report.fail(
                    "PAPP-REVIEW-001",
                    label,
                    "receipt canonical subject digest mismatch",
                )
        except ValueError as exc:
            report.fail(
                "PAPP-REVIEW-001",
                label,
                f"receipt subject set cannot be canonicalized: {exc}",
            )

    verdict = receipt.get("verdict", {})
    if not isinstance(verdict, dict) or verdict.get("value") != "pass":
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "final external-review acceptance requires an unqualified pass receipt",
        )
    invalid_outcomes = sorted(
        {
            str(row.get("outcome"))
            for row in checks
            if row.get("outcome") not in {"pass", "not_applicable"}
        }
    )
    if invalid_outcomes:
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "unqualified pass receipt contains check outcomes outside "
            f"pass/not_applicable: {invalid_outcomes}",
        )
    if any(
        row.get("disposition") != "closed"
        for row in _dict_rows(receipt.get("findings"))
    ):
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "review receipt contains a non-closed finding",
        )
    if set(_strings(receipt.get("claim_ids"))) != GOVERNED_CLAIM_IDS:
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "receipt must cover exactly the governed public claims",
        )
    if receipt.get("authority_consequence") not in {
        "owner_decision_required",
        "separate_release_gate_required",
    }:
        report.fail(
            "PAPP-REVIEW-001",
            label,
            "review must preserve a separate owner release decision",
        )

    if len(report.issues) == initial_issue_count:
        report.external_receipt_binding_checked = True
        report.external_receipt_subject_digest = subject_digest


def validate_root(
    root: Path = ROOT,
    *,
    force_fallback: bool = False,
    external_receipt: Path | None = None,
) -> ValidationReport:
    root = root.resolve()
    report = ValidationReport()
    profile_path = root / "method_profile.json"
    try:
        profile = load_json(profile_path)
    except (OSError, json.JSONDecodeError) as exc:
        report.fail("PAPP-JSON-001", "method_profile.json", f"cannot read method profile: {exc}")
        return report
    if not isinstance(profile, dict):
        report.fail("PAPP-JSON-001", "method_profile.json", "method profile must be an object")
        return report

    validate_inventory(root, profile, report)
    validate_identity(root, profile, report)
    instances = validate_json_instances(root, report, force_fallback=force_fallback)
    validate_cross_records(instances, root, report)
    scan_public_text(root, report)
    validate_paper_integrity(root, report)
    if external_receipt is not None:
        validate_external_review_receipt(root, Path(external_receipt), report)
    return report


def format_issue(issue: Issue) -> str:
    return f"{issue.severity.upper()} {issue.code} {issue.path}: {issue.message}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--external-receipt",
        type=Path,
        help="detached final review receipt; validates review coverage only",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = validate_root(
        external_receipt=args.external_receipt,
    )
    if report.ok:
        print(
            "paper-package integrity: pass "
            f"({report.checksum_count} checksums, {report.manifest_artifact_count} manifest artifacts, "
            f"{report.review_subject_count} review subjects)"
        )
        print(
            "papp-methodology validation: pass "
            f"({report.schema_count} schemas, {report.instance_count} instances, "
            f"schema-mode={report.schema_mode})"
        )
        if report.external_receipt_binding_checked:
            print(
                "external-review receipt binding: pass "
                f"(subject-digest={report.external_receipt_subject_digest}; "
                "exact candidate references and receipt structure checked; "
                "external evidence truth, reviewer identity/independence, and owner release decision are not established)"
            )
        for warning in report.warnings:
            print(format_issue(warning))
        return 0

    print("papp-methodology validation: fail")
    for issue in report.issues:
        print(format_issue(issue))
    for warning in report.warnings:
        print(format_issue(warning))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
