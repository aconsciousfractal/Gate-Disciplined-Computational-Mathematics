"""Author or check the immutable identity of the public Method Reference candidate.

The candidate consists of an exhaustive payload P, a manifest M, and a
checksum set S. M inventories P; S covers P + M and excludes itself. A
detached final review receipt may bind P + M + S without becoming a member of
P. Review, owner-authority, and distribution events remain outside the
content-addressed subject. This removes every self-hash and post-review
manifest mutation from the transition.

The default and ``--check`` modes are read-only. ``--write`` is the explicit
authoring operation that refreshes bound digests, the manifest, and checksums.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = "paper/paper_package_manifest.json"
CHECKSUM_PATH = "paper/SHA256SUMS.txt"
CONTROL_PATHS = [MANIFEST_PATH, CHECKSUM_PATH]
CHECKSUM_ARTIFACT_ID = "papp-method-reference-checksum-set"
GENERATED_SUFFIXES = {
    ".aux", ".bbl", ".blg", ".fdb_latexmk", ".fls", ".log", ".out",
    ".pyc", ".pyo", ".synctex.gz", ".toc",
}
GENERATED_NAMES = {".DS_Store", "Thumbs.db"}
GOVERNED_CLAIM_IDS = ["PMR-C001", "PMR-C002", "PMR-C003", "PMR-C004"]
SUBJECT_CANONICALIZATION = (
    "json-nfc-utf8-sort-keys-compact-exact-five-field-subject-refs-global-posix-utf8-bytewise-locator-order-v2"
)
PATH_ORDERING = "global_posix_utf8_bytewise_path_order_v1"
TARGET_PROJECT = "papp-method-reference-publication"
SUBJECT_REF_KEYS = (
    "record_id", "locator", "revision", "digest_algorithm", "digest",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _reject_json_constant(raw: str) -> None:
    raise ValueError(f"non-finite JSON number is forbidden: {raw}")


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(
            handle,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_json_constant,
        )
    if not isinstance(data, dict):
        raise ValueError(f"expected JSON object: {path}")
    return data


def json_bytes(data: dict[str, Any]) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_bytes(json_bytes(data))


def relative(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def posix_sorted(paths: list[str]) -> list[str]:
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate path in canonical path set")
    for path in paths:
        if not path or "\\" in path or path.startswith("/") or ".." in Path(path).parts:
            raise ValueError(f"unsafe non-POSIX repository path: {path!r}")
    return sorted(paths, key=lambda item: item.encode("utf-8"))


def is_generated(relative_path: str) -> bool:
    path = Path(relative_path)
    if any(part in {".git", "__pycache__"} for part in path.parts):
        return True
    if path.name in GENERATED_NAMES:
        return True
    return any(relative_path.endswith(suffix) for suffix in GENERATED_SUFFIXES)


def payload_paths() -> list[str]:
    paths = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        item = relative(path)
        if item in CONTROL_PATHS or is_generated(item):
            continue
        paths.append(item)
    return posix_sorted(paths)


def safe_target(relative_path: str) -> Path:
    if not relative_path or "\\" in relative_path:
        raise ValueError(f"unsafe public path: {relative_path!r}")
    candidate = (ROOT / relative_path).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValueError(f"path escapes repository: {relative_path!r}") from exc
    if not candidate.is_file():
        raise ValueError(f"missing public file: {relative_path!r}")
    return candidate


def artifact_id(relative_path: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", relative_path.lower()).strip("-")
    return f"papp-artifact-{slug}"


def artifact_type(relative_path: str) -> str:
    if relative_path == "paper/gate_disciplined_computational_mathematics.tex":
        return "manuscript_source"
    if relative_path == "paper/gate_disciplined_computational_mathematics.pdf":
        return "built_pdf"
    if relative_path == "paper/refs.bib":
        return "bibliography"
    if relative_path == "method_profile.json":
        return "method_profile"
    if relative_path == "LICENSE":
        return "license"
    if relative_path == "CITATION.cff":
        return "citation_metadata"
    if relative_path.startswith("records/"):
        return "governed_record"
    if relative_path.startswith("schemas/") and relative_path.endswith(".schema.json"):
        return "json_schema"
    if relative_path.startswith("templates/"):
        return "template"
    if relative_path.startswith("tests/"):
        return "hostile_test"
    if relative_path.startswith("scripts/"):
        return "tooling"
    if relative_path.startswith("examples/"):
        return "example"
    if relative_path.startswith("paper/"):
        return "paper_support"
    if relative_path.endswith(".md"):
        return "documentation"
    return "repository_metadata"


def claim_ids(relative_path: str) -> list[str]:
    governed = {"PMR-C002"}
    if relative_path in {
        "method_profile.json",
        "paper/gate_disciplined_computational_mathematics.tex",
        "paper/gate_disciplined_computational_mathematics.pdf",
        "paper/refs.bib",
        "records/method_reference/candidate_source_lock.json",
        "records/method_reference/claim_ledger.json",
        "records/method_reference/public_claim_boundary.json",
    }:
        governed.add("PMR-C001")
    if (
        relative_path.startswith(("scripts/", "tests/", "schemas/"))
        or relative_path in {
            "REPRODUCE.md", "paper/BUILD.md",
            "paper/gate_disciplined_computational_mathematics.pdf",
            "records/method_reference/experiment_ledger.json",
            "records/method_reference/software_capability.json",
        }
    ):
        governed.add("PMR-C003")
    if (
        "CASE_STUD" in relative_path
        or relative_path in {
            "paper/gate_disciplined_computational_mathematics.tex",
            "paper/gate_disciplined_computational_mathematics.pdf",
            "paper/refs.bib",
            "records/method_reference/case_study_source_lock.json",
        }
    ):
        governed.add("PMR-C004")
    return [claim for claim in GOVERNED_CLAIM_IDS if claim in governed]


def bound_record_errors() -> list[str]:
    errors: list[str] = []
    for path in sorted((ROOT / "records" / "method_reference").glob("*source_lock.json")):
        record = load_json(path)
        locator = record.get("source_locator")
        if isinstance(locator, dict) and locator.get("digest_subject") == "external_artifact":
            target = safe_target(str(locator.get("locator")))
            if locator.get("digest") != sha256(target):
                errors.append(f"stale source-lock digest: {relative(path)}")

    for capability_relative in [
        "records/method_reference/software_capability.json",
        "examples/minimal_project/software_capability.json",
    ]:
        capability_path = ROOT / capability_relative
        capability = load_json(capability_path)
        component = capability["component"]
        component_digest = sha256(safe_target(component["entry_point"]))
        if component.get("digest") != component_digest or capability.get("content_digest") != component_digest:
            errors.append(f"stale software-capability component digest: {relative(capability_path)}")
        for evidence in capability["execution_binding"]["evidence_refs"]:
            if evidence.get("digest") != sha256(safe_target(evidence["locator"])):
                errors.append(f"stale software-capability evidence digest: {capability_relative}:{evidence['locator']}")
    return errors


def refresh_bound_records() -> None:
    for path in sorted((ROOT / "records" / "method_reference").glob("*source_lock.json")):
        record = load_json(path)
        locator = record.get("source_locator")
        if isinstance(locator, dict) and locator.get("digest_subject") == "external_artifact":
            locator["digest"] = sha256(safe_target(str(locator.get("locator"))))
            write_json(path, record)

    for capability_relative in [
        "records/method_reference/software_capability.json",
        "examples/minimal_project/software_capability.json",
    ]:
        capability_path = ROOT / capability_relative
        capability = load_json(capability_path)
        component = capability["component"]
        component_digest = sha256(safe_target(component["entry_point"]))
        component["digest"] = component_digest
        capability["content_digest"] = component_digest
        for evidence in capability["execution_binding"]["evidence_refs"]:
            evidence["digest"] = sha256(safe_target(evidence["locator"]))
        write_json(capability_path, capability)


def claim_denominator(payload_count: int) -> int | None:
    ledger = load_json(ROOT / "records" / "method_reference" / "claim_ledger.json")
    for claim in ledger.get("claims", []):
        if isinstance(claim, dict) and claim.get("claim_id") == "PMR-C002":
            value = claim.get("denominator", {}).get("value")
            return value if isinstance(value, int) else None
    return None


def refresh_claim_denominator(payload_count: int) -> None:
    ledger_path = ROOT / "records" / "method_reference" / "claim_ledger.json"
    ledger = load_json(ledger_path)
    for claim in ledger.get("claims", []):
        if isinstance(claim, dict) and claim.get("claim_id") == "PMR-C002":
            claim["denominator"]["value"] = payload_count
    write_json(ledger_path, ledger)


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
    ordered_locators = posix_sorted([str(locator) for locator in locators])
    by_locator = {str(row["locator"]): row for row in projected}
    return [by_locator[locator] for locator in ordered_locators]


def canonical_subject_digest(subject_refs: list[dict[str, Any]]) -> str:
    payload = json.dumps(
        canonical_subject_refs(subject_refs), sort_keys=True,
        separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def canonical_candidate_revision() -> str:
    material = (
        b"PAPP-CANDIDATE-REVISION-V1\x00"
        + bytes.fromhex(sha256(ROOT / MANIFEST_PATH))
        + bytes.fromhex(sha256(ROOT / CHECKSUM_PATH))
    )
    return f"{TARGET_PROJECT}@sha256:{hashlib.sha256(material).hexdigest()}"


def artifact_rows(paths: list[str]) -> list[dict[str, Any]]:
    ids = [artifact_id(path) for path in paths]
    if len(ids) != len(set(ids)):
        raise ValueError("artifact ID collision in exhaustive payload")
    manuscript_id = artifact_id("paper/gate_disciplined_computational_mathematics.tex")
    rows: list[dict[str, Any]] = []
    for item in paths:
        row: dict[str, Any] = {
            "artifact_id": artifact_id(item),
            "path": item,
            "artifact_type": artifact_type(item),
            "sha256": sha256(safe_target(item)),
            "source_state": "not_applicable",
            "reproduction_state": "checked_in_only",
            "claim_ids": claim_ids(item),
        }
        if item == "paper/gate_disciplined_computational_mathematics.pdf":
            row["source_state"] = "bound"
            row["source_ref"] = manuscript_id
            row["reproduction_state"] = "reproduced"
        rows.append(row)
    return rows


def normalized_manifest(current: dict[str, Any], paths: list[str]) -> dict[str, Any]:
    manifest = json.loads(json.dumps(current))
    review_subjects = posix_sorted(paths + CONTROL_PATHS)
    manifest.pop("release_status", None)
    manifest.pop("release_evidence", None)
    manifest["document_status"] = "versioned_reference"
    manifest["governed_claim_ids"] = GOVERNED_CLAIM_IDS
    manifest["production_disclosure"] = {
        "agent_assisted": True,
        "record_ref": "PMR-AGENT-001",
        "record_path": "records/method_reference/agent_exposure.json",
        "independence_state": "not_established",
    }
    manifest["inventory_scope"] = {
        "mode": "exhaustive_payload", "root": ".",
        "selection_rule": "all_regular_files_except_declared_control_paths_and_generated_exclusions",
        "payload_count": len(paths), "control_paths": CONTROL_PATHS,
        "generated_exclusions": sorted(GENERATED_SUFFIXES) + sorted(GENERATED_NAMES) + [".git/", "__pycache__/"],
    }
    manifest["checksum_relation"] = {
        "artifact_id": CHECKSUM_ARTIFACT_ID, "path": CHECKSUM_PATH,
        "algorithm": "sha256", "coverage": "payload_plus_manifest_excluding_checksum_self",
        "manifest_path": MANIFEST_PATH, "ordering": PATH_ORDERING,
        "self_exclusion_reason": "A checksum file cannot contain a stable digest of its own bytes; a detached final review receipt can bind the unchanged candidate.",
    }
    manifest["review_subject_contract"] = {
        "subject_count": len(review_subjects), "subject_paths": review_subjects,
        "canonicalization": SUBJECT_CANONICALIZATION,
        "digest_state": "computed_in_detached_review_receipt",
    }
    manifest["artifacts"] = artifact_rows(paths)
    manifest["distribution_contract"] = [{
        "relation_id": "papp-method-reference-v0-2-0-distribution-contract",
        "subject_paths": review_subjects,
        "subject_identity": "payload_manifest_checksum_content_addressed",
        "review_receipt_location": "detached_external_record",
        "owner_authority_location": "separate_external_owner_event",
        "distribution_event_location": "external_git_history_or_distribution_receipt",
        "boundary_ref": "PMR-BOUNDARY-001",
    }]
    return manifest


def checksum_bytes(paths: list[str]) -> bytes:
    members = posix_sorted(paths + [MANIFEST_PATH])
    return ("\n".join(f"{sha256(safe_target(item))}  {item}" for item in members) + "\n").encode("utf-8")


def subject_refs(paths: list[str], manifest: dict[str, Any]) -> list[dict[str, Any]]:
    review_subjects = posix_sorted(paths + CONTROL_PATHS)
    subject_ids = {item: artifact_id(item) for item in paths}
    subject_ids[MANIFEST_PATH] = manifest["record_id"]
    subject_ids[CHECKSUM_PATH] = CHECKSUM_ARTIFACT_ID
    revision = canonical_candidate_revision()
    return [{
        "record_id": subject_ids[item], "locator": item,
        "revision": revision, "digest_algorithm": "sha256",
        "digest": sha256(safe_target(item)),
    } for item in review_subjects]


def check_identity() -> tuple[list[str], list[str], dict[str, Any]]:
    errors = bound_record_errors()
    paths = payload_paths()
    if claim_denominator(len(paths)) != len(paths):
        errors.append("PMR-C002 denominator is stale")
    manifest_path = ROOT / MANIFEST_PATH
    manifest = load_json(manifest_path)
    expected_manifest = normalized_manifest(manifest, paths)
    if manifest_path.read_bytes() != json_bytes(expected_manifest):
        errors.append("candidate manifest is stale or non-canonical")
    if (ROOT / CHECKSUM_PATH).read_bytes() != checksum_bytes(paths):
        errors.append("checksum set is stale or non-canonical")
    return errors, paths, manifest


def write_identity() -> None:
    refresh_bound_records()
    paths = payload_paths()
    refresh_claim_denominator(len(paths))
    paths = payload_paths()
    manifest_path = ROOT / MANIFEST_PATH
    write_json(manifest_path, normalized_manifest(load_json(manifest_path), paths))
    (ROOT / CHECKSUM_PATH).write_bytes(checksum_bytes(paths))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify identity without writing (default)")
    mode.add_argument("--write", action="store_true", help="author and rewrite candidate identity files")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.write:
        write_identity()
    errors, paths, manifest = check_identity()
    if errors:
        print("candidate identity: fail")
        for error in errors:
            print(f"ERROR {error}")
        return 1
    refs = subject_refs(paths, manifest)
    print(f"candidate identity: pass ({'written and checked' if args.write else 'read-only check'})")
    print(f"payload files: {len(paths)}")
    print(f"checksum members: {len(posix_sorted(paths + [MANIFEST_PATH]))}")
    print(f"review subjects: {len(refs)}")
    print(f"manifest sha256: {sha256(ROOT / MANIFEST_PATH)}")
    print(f"checksum sha256: {sha256(ROOT / CHECKSUM_PATH)}")
    print(f"canonical review-subject digest: {canonical_subject_digest(refs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
