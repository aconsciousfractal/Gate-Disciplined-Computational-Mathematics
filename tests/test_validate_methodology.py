"""Hostile tests for the public PAPP Method Reference validator.

The suite deliberately uses ``unittest`` methods instead of language-level
``assert`` statements so that every check remains active under ``python -O``.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "papp_validate_methodology",
    ROOT / "scripts" / "validate_methodology.py",
)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import bootstrap
    raise RuntimeError("cannot load the public validator")
VALIDATOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VALIDATOR
SPEC.loader.exec_module(VALIDATOR)


def load_json(relative: str) -> dict:
    with (ROOT / relative).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def schema_errors(schema_name: str, instance: dict) -> list[str]:
    schema = load_json(f"schemas/{schema_name}")
    checker = jsonschema.Draft202012Validator(
        schema,
        format_checker=jsonschema.FormatChecker(),
    )
    return [error.message for error in checker.iter_errors(instance)]


def example_instances() -> list[tuple[Path, dict]]:
    rows: list[tuple[Path, dict]] = []
    for path in sorted((ROOT / "examples").rglob("*.json")):
        rows.append((path, load_json(path.relative_to(ROOT).as_posix())))
    return rows


def candidate_instances() -> list[tuple[Path, dict]]:
    rows: list[tuple[Path, dict]] = []
    for path in sorted((ROOT / "records").rglob("*.json")):
        rows.append((path, load_json(path.relative_to(ROOT).as_posix())))
    manifest = ROOT / VALIDATOR.MANIFEST_PATH
    rows.append((manifest, load_json(VALIDATOR.MANIFEST_PATH)))
    return rows


def find_instance(
    instances: list[tuple[Path, dict]],
    relative: str,
) -> dict:
    target = (ROOT / relative).resolve()
    for path, data in instances:
        if path.resolve() == target:
            return data
    raise KeyError(relative)


def cross_report(instances: list[tuple[Path, dict]]) -> object:
    report = VALIDATOR.ValidationReport()
    VALIDATOR.validate_cross_records(instances, ROOT, report)
    return report


def issue_messages(report: object) -> list[str]:
    return [issue.message for issue in report.issues]


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def build_external_review_receipt(directory: Path) -> Path:
    manifest = load_json(VALIDATOR.MANIFEST_PATH)
    payload = VALIDATOR.discover_payload_paths(ROOT)
    locators = VALIDATOR.posix_sorted(
        payload + [VALIDATOR.MANIFEST_PATH, VALIDATOR.CHECKSUM_PATH]
    )
    artifact_ids = {row["path"]: row["artifact_id"] for row in manifest["artifacts"]}
    artifact_ids[VALIDATOR.MANIFEST_PATH] = manifest["record_id"]
    artifact_ids[VALIDATOR.CHECKSUM_PATH] = VALIDATOR.CHECKSUM_ARTIFACT_ID
    revision = VALIDATOR.canonical_candidate_revision(ROOT)
    refs = [
        {
            "record_id": artifact_ids[locator],
            "locator": locator,
            "revision": revision,
            "digest_algorithm": "sha256",
            "digest": VALIDATOR.sha256(ROOT / locator),
        }
        for locator in locators
    ]
    receipt = {
        "method_version": "v0.2.0",
        "record_type": "review_receipt",
        "record_id": "test-external-review-receipt",
        "lifecycle_status": "active",
        "review_id": "test-external-review-receipt",
        "review_receipt_id": "test-external-review-receipt",
        "project_id": VALIDATOR.TARGET_PROJECT,
        "subject_refs": refs,
        "subject_manifest": {
            "member_record_ids": [row["record_id"] for row in refs],
            "digest_algorithm": "sha256",
            "digest": VALIDATOR.canonical_subject_digest(refs),
            "canonicalization": VALIDATOR.SUBJECT_CANONICALIZATION,
        },
        "objective": "Review the complete frozen candidate before any owner release decision.",
        "method": "Run the declared checks and inspect every canonical review subject.",
        "included_scope": [
            "The exact candidate payload, manifest, checksum, and four governed public claims."
        ],
        "excluded_scope": [
            "No release approval, publication event, or reviewer independence is represented."
        ],
        "checks": [
            {
                "check_id": check_id,
                "outcome": "pass",
                "evidence_note": (
                    f"Synthetic fixture completed {check_id} using the normative "
                    "red-team catalog and reviewer procedure."
                ),
                "candidate_evidence_refs": [
                    "README_REVIEWER.md",
                    "docs/RED_TEAM_STANDARD.md",
                ],
            }
            for check_id in VALIDATOR.REQUIRED_REVIEW_CHECK_IDS
        ],
        "findings": [],
        "reviewer": {
            "identity_or_role": "test-fixture-reviewer",
            "independence_disclosure": "Synthetic test fixture; no independence is claimed.",
            "authority": "advisory_only",
            "authority_ref": None,
            "exposure": {
                "model": "not_applicable",
                "person": "not_applicable",
                "organization": "not_applicable",
                "data": "seen",
                "task_material": "seen",
            },
        },
        "verdict": {
            "vocabulary": "papp-review-v0.2",
            "value": "pass",
            "semantics": "Only the exact candidate review checks passed.",
        },
        "claim_ids": sorted(VALIDATOR.GOVERNED_CLAIM_IDS),
        "authority_consequence": "owner_decision_required",
        "timestamp": "2026-08-31T12:00:00Z",
        "nonclaims": [
            "This receipt does not grant release authority or represent a publication event."
        ],
    }
    receipt_path = directory / "review_receipt.json"
    write_json(receipt_path, receipt)
    return receipt_path


class SchemaContractTests(unittest.TestCase):
    def test_all_schemas_are_valid_draft_2020_12(self) -> None:
        schemas = sorted((ROOT / "schemas").glob("*.schema.json"))
        self.assertEqual(11, len(schemas))
        for path in schemas:
            jsonschema.Draft202012Validator.check_schema(load_json(path.relative_to(ROOT).as_posix()))

    def test_all_examples_validate_against_declared_schema(self) -> None:
        count = 0
        for path in sorted((ROOT / "examples").rglob("*.json")):
            schema_name = VALIDATOR.SCHEMA_MAP.get(path.name)
            self.assertIsNotNone(schema_name, path.as_posix())
            errors = schema_errors(schema_name, load_json(path.relative_to(ROOT).as_posix()))
            self.assertEqual([], errors, f"{path}: {errors}")
            count += 1
        self.assertEqual(12, count)

    def test_candidate_records_validate_against_record_type_schema(self) -> None:
        count = 0
        for path in sorted((ROOT / "records").rglob("*.json")):
            data = load_json(path.relative_to(ROOT).as_posix())
            schema_name = VALIDATOR.RECORD_SCHEMA_MAP.get(data.get("record_type"))
            self.assertIsNotNone(schema_name, path.as_posix())
            errors = schema_errors(schema_name, data)
            self.assertEqual([], errors, f"{path}: {errors}")
            count += 1
        self.assertEqual(9, count)

    def test_additional_properties_are_additively_compatible(self) -> None:
        intake = load_json("examples/minimal_project/problem_intake.json")
        intake["future_extension"] = {"declared": True}
        self.assertEqual([], schema_errors("problem_intake.schema.json", intake))

    def test_profile_catalog_spine_and_mapping_are_frozen(self) -> None:
        profile = load_json("method_profile.json")
        self.assertEqual(
            VALIDATOR.PROFILE_IDS,
            [row["profile_id"] for row in profile["profiles"]],
        )
        spine = profile["record_spine"]
        self.assertEqual(VALIDATOR.LOGICAL_ENTITY_IDS, set(spine["logical_entities"]))
        self.assertIn("applies_to", spine["relation_types"])
        self.assertEqual(
            [
                "source->work",
                "work->production",
                "production->artifact",
                "artifact->statement",
                "statement->applicability",
                "applicability->claim",
            ],
            spine["typed_spine_edges"],
        )

    def test_promoted_claim_requires_support_review_authority_and_known_status(self) -> None:
        ledger = load_json("examples/minimal_project/claim_ledger.json")
        claim = ledger["claims"][0]
        claim["status"] = "promoted"
        claim["knowledge_status"] = "unknown"
        claim["authority_ref"] = None
        claim["review_refs"] = []
        self.assertGreater(len(schema_errors("claim_ledger.schema.json", ledger)), 0)

    def test_route_reopen_and_terminal_invariants_fail_closed(self) -> None:
        plan = load_json("examples/minimal_project/route_plan.json")
        route = plan["routes"][0]
        route["human_reopen"]["allowed"] = True
        route["human_reopen"]["authority_required"] = False
        route["human_reopen"]["authority_ref"] = None
        route["terminal_state"] = "closed"
        self.assertGreater(len(schema_errors("route_plan.schema.json", plan)), 0)

    def test_noncurrent_source_cannot_receive_support_credit(self) -> None:
        source = load_json("examples/minimal_project/source_lock.json")
        source["source_lifecycle"] = "unknown"
        source["support_credit"] = "allowed"
        self.assertGreater(len(schema_errors("source_lock.schema.json", source)), 0)

    def test_granted_problem_authority_requires_real_reference(self) -> None:
        intake = load_json("examples/minimal_project/problem_intake.json")
        intake["authority"]["release_authority"] = "granted"
        intake["authority"]["authority_ref"] = None
        self.assertGreater(len(schema_errors("problem_intake.schema.json", intake)), 0)

    def test_owner_delegated_receipt_is_not_supported(self) -> None:
        receipt = load_json("examples/minimal_project/review_receipt.json")
        receipt["reviewer"]["authority"] = "owner_delegated"
        receipt["reviewer"]["authority_ref"] = "AUTHORITY-DOES-NOT-EXIST"
        self.assertGreater(len(schema_errors("review_receipt.schema.json", receipt)), 0)

    def test_review_receipt_freezes_complete_normative_check_catalog(self) -> None:
        schema = load_json("schemas/review_receipt.schema.json")
        required = set(VALIDATOR.REQUIRED_REVIEW_CHECK_IDS)
        check_contract = schema["properties"]["checks"]
        self.assertEqual(18, check_contract["minItems"])
        self.assertEqual(18, check_contract["maxItems"])
        self.assertEqual(
            required,
            set(check_contract["items"]["properties"]["check_id"]["enum"]),
        )
        receipt = load_json("examples/minimal_project/review_receipt.json")
        self.assertEqual(
            required,
            {row["check_id"] for row in receipt["checks"]},
        )

    def test_experiment_evidence_classes_exclude_proof_and_certificate_claims(self) -> None:
        ledger = load_json("examples/minimal_project/experiment_ledger.json")
        for forbidden in ["theorem_import", "internal_theorem", "formal_proof", "certified_finite_result"]:
            hostile = copy.deepcopy(ledger)
            hostile["experiments"][0]["evidence_class"] = forbidden
            self.assertGreater(
                len(schema_errors("experiment_ledger.schema.json", hostile)),
                0,
                forbidden,
            )

    def test_advisory_red_team_cannot_promote_or_grant_release(self) -> None:
        report = load_json("examples/minimal_project/red_team_report.json")
        report["promotion_allowed"] = True
        report["authority_boundary"]["release_authority"] = "granted"
        self.assertGreater(len(schema_errors("red_team_report.schema.json", report)), 0)

    def test_versioned_reference_distribution_contract_excludes_temporal_state(self) -> None:
        manifest = load_json("examples/minimal_project/paper_package_manifest.json")
        self.assertEqual([], schema_errors("paper_package_manifest.schema.json", manifest))
        for field, value in (
            ("release_status", "unreleased_external_review_candidate"),
            ("release_evidence", []),
        ):
            hostile = copy.deepcopy(manifest)
            hostile[field] = value
            self.assertGreater(
                len(schema_errors("paper_package_manifest.schema.json", hostile)),
                0,
                field,
            )
        embedded = copy.deepcopy(manifest)
        embedded["distribution_contract"][0]["review_state"] = "pending"
        self.assertGreater(len(schema_errors("paper_package_manifest.schema.json", embedded)), 0)

    def test_reviewer_cannot_accept_risk_on_owner_behalf(self) -> None:
        for disposition in ("accepted_risk", "owner_decision_required"):
            receipt = load_json("examples/minimal_project/review_receipt.json")
            receipt["findings"][0]["disposition"] = disposition
            self.assertGreater(
                len(schema_errors("review_receipt.schema.json", receipt)),
                0,
                disposition,
            )

    def test_bound_or_reproduced_artifact_requires_digest(self) -> None:
        manifest = load_json("examples/minimal_project/paper_package_manifest.json")
        del manifest["artifacts"][0]["sha256"]
        self.assertGreater(len(schema_errors("paper_package_manifest.schema.json", manifest)), 0)

    def test_replay_capability_requires_execution_binding(self) -> None:
        capability = load_json("examples/minimal_project/software_capability.json")
        del capability["execution_binding"]
        self.assertGreater(len(schema_errors("software_capability.schema.json", capability)), 0)


class CrossRecordInvariantTests(unittest.TestCase):
    def test_example_cross_record_set_passes(self) -> None:
        report = cross_report(example_instances())
        self.assertEqual([], [VALIDATOR.format_issue(issue) for issue in report.issues])

    def test_self_applying_candidate_cross_record_set_passes(self) -> None:
        report = cross_report(candidate_instances())
        self.assertEqual([], [VALIDATOR.format_issue(issue) for issue in report.issues])

    def test_candidate_profile_evasion_is_rejected(self) -> None:
        instances = candidate_instances()
        manifest = find_instance(instances, VALIDATOR.MANIFEST_PATH)
        for row in manifest["profile_applicability"]:
            if row["profile_id"] in {"core", "source_provenance", "agent_exposure", "software_capability", "public_release"}:
                row["state"] = "not_applicable"
                row["trigger_refs"] = []
        report = cross_report(instances)
        profile_issues = [issue for issue in report.issues if issue.code == "PAPP-PROFILE-001"]
        self.assertGreaterEqual(len(profile_issues), 5)

    def test_candidate_empty_claim_surface_cannot_pass_vacuously(self) -> None:
        instances = candidate_instances()
        ledger = find_instance(instances, "records/method_reference/claim_ledger.json")
        boundary = find_instance(instances, "records/method_reference/public_claim_boundary.json")
        manifest = find_instance(instances, VALIDATOR.MANIFEST_PATH)
        ledger["claims"] = []
        ledger["nonclaims"] = []
        boundary["claim_ids"] = []
        boundary["nonclaim_ids"] = []
        manifest["governed_claim_ids"] = []
        for artifact in manifest["artifacts"]:
            artifact["claim_ids"] = []
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("non-vacuous governed claim set" in message for message in messages))
        self.assertTrue(any("nonclaim IDs must be non-empty" in message for message in messages))

    def test_candidate_payload_and_control_subject_equations_are_exact(self) -> None:
        instances = candidate_instances()
        manifest = find_instance(instances, VALIDATOR.MANIFEST_PATH)
        manifest["artifacts"].pop()
        manifest["distribution_contract"][0]["subject_paths"].remove(VALIDATOR.CHECKSUM_PATH)
        manifest["review_subject_contract"]["subject_paths"].remove(VALIDATOR.MANIFEST_PATH)
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("artifact set must exactly equal" in message for message in messages))
        self.assertTrue(any("distribution subjects must exactly equal" in message for message in messages))
        self.assertTrue(any("review_subject_contract must exactly cover" in message for message in messages))

    def test_candidate_cannot_hide_missing_exposure_or_capability(self) -> None:
        instances = [
            (path, data)
            for path, data in candidate_instances()
            if data.get("record_type") not in {"agent_exposure", "software_capability"}
        ]
        manifest = find_instance(instances, VALIDATOR.MANIFEST_PATH)
        for row in manifest["profile_applicability"]:
            if row["profile_id"] in {"agent_exposure", "software_capability"}:
                row["state"] = "not_applicable"
                row["trigger_refs"] = []
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("exactly one agent_exposure" in message for message in messages))
        self.assertTrue(any("exactly one software_capability" in message for message in messages))
        self.assertGreaterEqual(sum(issue.code == "PAPP-PROFILE-001" for issue in report.issues), 2)

    def test_ceiling_independence_and_positive_order(self) -> None:
        instances = example_instances()
        ledger = find_instance(instances, "examples/minimal_project/claim_ledger.json")
        claim = ledger["claims"][0]
        claim["claim_ceiling"] = "CL6_formal_proof"
        claim["support_ceiling"] = "CL2_finite_replay"
        report = cross_report(instances)
        relevant = [message for message in issue_messages(report) if "TOY-C001" in message and "ceiling" in message]
        self.assertEqual([], relevant)

        claim["claim_level"] = "CL6_formal_proof"
        report = cross_report(instances)
        self.assertTrue(any("claim_level exceeds support_ceiling" in message for message in issue_messages(report)))

    def test_positive_support_reference_must_reach_claim_level(self) -> None:
        instances = example_instances()
        claim = find_instance(instances, "examples/minimal_project/claim_ledger.json")["claims"][0]
        claim["claim_level"] = "CL6_formal_proof"
        claim["claim_ceiling"] = "CL6_formal_proof"
        claim["support_ceiling"] = "CL6_formal_proof"
        for support in claim["support_refs"]:
            support["support_ceiling"] = "CL0_observation"
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("no epistemically positive support_ref reaches claim_level" in message for message in messages))
        self.assertTrue(any("top-level support_ceiling exceeds every positive support_ref" in message for message in messages))

    def test_special_claim_state_invariants(self) -> None:
        instances = example_instances()
        claim = find_instance(instances, "examples/minimal_project/claim_ledger.json")["claims"][0]
        claim["claim_level"] = "CLB_blocked"
        claim["status"] = "active"
        report = cross_report(instances)
        self.assertTrue(any("CLB requires status=blocked" in message for message in issue_messages(report)))

    def test_cross_project_route_and_support_resolution_is_rejected(self) -> None:
        instances = example_instances()
        ledger = find_instance(instances, "examples/finite_replay_toy/experiment_ledger.json")
        ledger["project_id"] = "hostile-other-project"
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("cross-project route_id" in message for message in messages))
        self.assertTrue(any("cross-project experiment claim_id" in message for message in messages))

    def test_dangling_authority_reference_is_rejected(self) -> None:
        instances = example_instances()
        intake = find_instance(instances, "examples/minimal_project/problem_intake.json")
        intake["authority"]["authority_ref"] = "authority-that-does-not-exist"
        report = cross_report(instances)
        self.assertTrue(any("unresolved authority.authority_ref" in message for message in issue_messages(report)))

    def test_receipt_ids_manifest_and_pass_semantics_are_enforced(self) -> None:
        instances = example_instances()
        receipt = find_instance(instances, "examples/minimal_project/review_receipt.json")
        receipt["review_receipt_id"] = "different-id"
        receipt["subject_manifest"]["member_record_ids"] = []
        receipt["checks"][0]["outcome"] = "fail"
        receipt["findings"][0]["disposition"] = "owner_decision_required"
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("must be identical" in message for message in messages))
        self.assertTrue(any("member_record_ids must exactly match" in message for message in messages))
        self.assertTrue(any("pass verdict is incompatible with a failed check" in message for message in messages))
        self.assertTrue(any("pass verdict is incompatible with any non-closed finding" in message for message in messages))

    def test_claim_review_must_cover_claim_and_exact_ledger_bytes(self) -> None:
        instances = example_instances()
        receipt = find_instance(instances, "examples/minimal_project/review_receipt.json")
        receipt["claim_ids"].remove("FRT-C001")
        for subject in receipt["subject_refs"]:
            if subject["record_id"] == "finite-replay-toy-claim-ledger":
                subject["locator"] = "examples/minimal_project/claim_ledger.json"
                subject["digest"] = VALIDATOR.sha256(ROOT / "examples/minimal_project/claim_ledger.json")
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("review receipt does not govern this claim" in message for message in messages))
        self.assertTrue(any("review receipt does not bind the exact claim-ledger bytes" in message for message in messages))
        self.assertTrue(any("subject record_id does not identify locator bytes" in message for message in messages))

    def test_advisory_report_with_critical_finding_cannot_clear_block(self) -> None:
        instances = example_instances()
        red = find_instance(instances, "examples/minimal_project/red_team_report.json")
        red["tests"][0]["severity"] = "critical"
        red["blocked_publication"] = False
        report = cross_report(instances)
        self.assertTrue(any("blocked_publication=false is incompatible" in message for message in issue_messages(report)))

    def test_candidate_subjects_are_exact_artifact_set(self) -> None:
        instances = candidate_instances()
        manifest = find_instance(instances, VALIDATOR.MANIFEST_PATH)
        manifest["distribution_contract"][0]["subject_paths"].pop()
        report = cross_report(instances)
        self.assertTrue(any("requires an invariant distribution contract" in message for message in issue_messages(report)))

    def test_distribution_contract_locations_are_invariant(self) -> None:
        instances = example_instances()
        manifest = find_instance(instances, "examples/minimal_project/paper_package_manifest.json")
        row = manifest["distribution_contract"][0]
        row["review_receipt_location"] = "embedded_in_candidate"
        report = cross_report(instances)
        self.assertTrue(any("review_receipt_location must be" in message for message in issue_messages(report)))

    def test_distribution_subjects_must_be_artifacts_and_boundary_covers_claims(self) -> None:
        instances = example_instances()
        manifest = find_instance(instances, "examples/minimal_project/paper_package_manifest.json")
        manifest["distribution_contract"][0]["subject_paths"].append("README.md")
        boundary = find_instance(instances, "examples/minimal_project/public_claim_boundary.json")
        boundary["claim_ids"].remove("FRT-C001")
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("distribution subjects must be declared artifact paths" in message for message in messages))
        self.assertTrue(any("subject artifact claims missing from public boundary" in message for message in messages))

    def test_distribution_event_location_cannot_be_embedded_state(self) -> None:
        instances = example_instances()
        manifest = find_instance(instances, "examples/minimal_project/paper_package_manifest.json")
        manifest["distribution_contract"][0]["distribution_event_location"] = "embedded_state"
        report = cross_report(instances)
        self.assertTrue(any("distribution_event_location must be" in message for message in issue_messages(report)))

    def test_capability_digest_command_and_evidence_are_bound(self) -> None:
        instances = example_instances()
        capability = find_instance(instances, "examples/minimal_project/software_capability.json")
        capability["content_digest"] = "f" * 64
        capability["execution_binding"]["command"] = "python -c pass"
        report = cross_report(instances)
        messages = issue_messages(report)
        self.assertTrue(any("component.digest and content_digest must be identical" in message for message in messages))
        self.assertTrue(any("bind the exact declared command" in message for message in messages))

    def test_nested_wrong_types_never_raise_traceback(self) -> None:
        instances = example_instances()
        find_instance(instances, "examples/minimal_project/claim_ledger.json")["claims"] = ["bad"]
        find_instance(instances, "examples/minimal_project/route_plan.json")["routes"] = None
        report = cross_report(instances)
        self.assertIsInstance(report.issues, list)
        self.assertGreater(
            len(schema_errors("claim_ledger.schema.json", {"project_id": "x", "claims": ["bad"]})),
            0,
        )

    def test_manuscript_identity_contract_uses_structured_controls(self) -> None:
        manuscript = (
            ROOT / "paper" / "gate_disciplined_computational_mathematics.tex"
        ).read_text(encoding="utf-8")
        for required in (
            r"M &:= \operatorname{Manifest}(P)",
            r"S &:= \operatorname{Checksums}(P\cup\{M\})",
            r"Q &:= \operatorname{SubjectRefs}(P\cup\{M,S\})",
            r"D &:= \operatorname{SHA256}(\operatorname{Canon}(Q))",
            r"R.\mathtt{subject\_refs} &:= Q",
            r"R.\mathtt{subject\_manifest.digest} &:= D",
            "structured control artifacts, not scalar digests",
        ):
            self.assertIn(required, manuscript)
        for forbidden in (r"M=H(P)", r"S=H(P\cup\{M\})", r"R=H(P\cup\{M,S\})"):
            self.assertNotIn(forbidden, manuscript)
        receipt_schema = load_json("schemas/review_receipt.schema.json")
        self.assertEqual(
            {
                "record_id", "locator", "revision", "digest_algorithm", "digest",
            },
            set(receipt_schema["properties"]["subject_refs"]["items"]["required"]),
        )
        self.assertEqual(
            {
                "identity_or_role", "independence_disclosure", "authority",
                "authority_ref", "exposure",
            },
            set(receipt_schema["properties"]["reviewer"]["required"]),
        )
        receipt_appendix = manuscript.split(r"\subsection{Review receipt}", 1)[1].split(
            r"\subsection{Software capability}", 1
        )[0]
        self.assertIn(
            "subject_refs[] { record_id, locator, revision, digest_algorithm, digest }",
            receipt_appendix,
        )
        self.assertIn(
            "reviewer { identity_or_role, independence_disclosure, authority,",
            receipt_appendix,
        )
        self.assertIn("authority_ref, exposure }", receipt_appendix)
        self.assertNotIn("digest_or_revision", receipt_appendix)
        self.assertNotIn("reviewer { role,", receipt_appendix)
        self.assertGreater(
            len(schema_errors("route_plan.schema.json", {"project_id": "x", "routes": None})),
            0,
        )


class ExternalReviewReceiptTests(unittest.TestCase):
    def test_exact_detached_review_receipt_passes_without_granting_release(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            receipt_path = build_external_review_receipt(Path(temporary))
            report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
            self.assertTrue(report.external_receipt_binding_checked)
            self.assertIsInstance(report.external_receipt_subject_digest, str)
            self.assertFalse(
                any("release authority" in message for message in issue_messages(report))
            )
            self.assertEqual([], [VALIDATOR.format_issue(issue) for issue in report.issues])

    def test_unresolved_authority_evidence_and_fake_signature_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            receipt_path = build_external_review_receipt(Path(temporary))
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["reviewer"]["authority"] = "owner_delegated"
            receipt["reviewer"]["authority_ref"] = "AUTHORITY-DOES-NOT-EXIST"
            receipt["checks"][0]["candidate_evidence_refs"] = [
                "EVIDENCE-DOES-NOT-EXIST"
            ]
            receipt["owner_signature"] = {"claimed": "fake"}
            write_json(receipt_path, receipt)
            report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
            messages = issue_messages(report)
            self.assertFalse(report.external_receipt_binding_checked)
            self.assertTrue(any("owner-delegated authority" in item for item in messages))
            self.assertTrue(any("unresolved candidate evidence" in item for item in messages))
            self.assertTrue(any("owner_signature" in item for item in messages))

    def test_review_receipt_must_remain_outside_candidate(self) -> None:
        report = VALIDATOR.ValidationReport()
        VALIDATOR.validate_external_review_receipt(
            ROOT,
            ROOT / "examples" / "minimal_project" / "review_receipt.json",
            report,
        )
        self.assertTrue(
            any(
                "must remain outside the reviewed candidate" in message
                for message in issue_messages(report)
            )
        )

    def test_subject_order_revision_extra_field_and_byte_replay_fail(self) -> None:
        mutations = [
            lambda receipt: receipt["subject_refs"].__setitem__(
                slice(0, 2), list(reversed(receipt["subject_refs"][:2]))
            ),
            lambda receipt: receipt["subject_refs"][0].__setitem__(
                "revision", "false-revision"
            ),
            lambda receipt: receipt["subject_refs"][0].__setitem__(
                "extra", "identity-fork"
            ),
            lambda receipt: receipt["subject_refs"][0].__setitem__(
                "digest", "0" * 64
            ),
        ]
        expected = (
            "globally ordered P + M + S",
            "subject revision mismatch",
            "exactly five canonical fields",
            "subject digest mismatch",
        )
        for mutate, message in zip(mutations, expected):
            with self.subTest(message=message), tempfile.TemporaryDirectory() as temporary:
                receipt_path = build_external_review_receipt(Path(temporary))
                receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
                mutate(receipt)
                write_json(receipt_path, receipt)
                report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
                self.assertTrue(
                    any(message in item for item in issue_messages(report))
                )

    def test_duplicate_nonfinite_and_blocking_receipts_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            receipt_path = build_external_review_receipt(Path(temporary))
            raw = receipt_path.read_text(encoding="utf-8")
            receipt_path.write_text(
                raw.replace(
                    '"record_id":',
                    '"record_id": "duplicate",\n  "record_id":',
                    1,
                ),
                encoding="utf-8",
            )
            report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
            self.assertTrue(
                any("duplicate JSON key" in message for message in issue_messages(report))
            )
        with tempfile.TemporaryDirectory() as temporary:
            nonfinite = Path(temporary) / "nonfinite.json"
            nonfinite.write_text('{"value": NaN}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "non-finite JSON number"):
                VALIDATOR.load_json_strict(nonfinite)
        with tempfile.TemporaryDirectory() as temporary:
            receipt_path = build_external_review_receipt(Path(temporary))
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["verdict"]["value"] = "hold"
            receipt["findings"] = [
                {
                    "severity": "high",
                    "statement": "Unresolved review blocker.",
                    "locator": "README.md",
                    "disposition": "blocks_release",
                }
            ]
            write_json(receipt_path, receipt)
            report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
            messages = issue_messages(report)
            self.assertTrue(any("unqualified pass" in message for message in messages))
            self.assertTrue(any("non-closed finding" in message for message in messages))

    def test_pass_receipt_cannot_carry_owner_decision_finding(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            receipt_path = build_external_review_receipt(Path(temporary))
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["findings"] = [
                {
                    "severity": "critical",
                    "statement": "Owner must decide whether to accept this risk.",
                    "locator": "README.md",
                    "disposition": "owner_decision_required",
                }
            ]
            write_json(receipt_path, receipt)
            report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
            self.assertFalse(report.external_receipt_binding_checked)
            self.assertTrue(any("non-closed finding" in message for message in issue_messages(report)))

    def test_unqualified_pass_rejects_warning_outcome(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            receipt_path = build_external_review_receipt(Path(temporary))
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["checks"][0]["outcome"] = "warning"
            self.assertGreater(
                len(schema_errors("review_receipt.schema.json", receipt)),
                0,
            )
            write_json(receipt_path, receipt)
            report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
            self.assertFalse(report.external_receipt_binding_checked)
            self.assertTrue(
                any(
                    "outside pass/not_applicable" in message
                    for message in issue_messages(report)
                )
            )

    def test_required_review_checks_reject_trust_me_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            receipt_path = build_external_review_receipt(Path(temporary))
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["method"] = "No inspection or execution was performed."
            receipt["checks"] = [
                {
                    "check_id": "TRUST-ME",
                    "outcome": "pass",
                    "evidence_note": "No evidence was inspected.",
                    "candidate_evidence_refs": ["README_REVIEWER.md"],
                }
            ]
            self.assertGreater(
                len(schema_errors("review_receipt.schema.json", receipt)),
                0,
            )
            write_json(receipt_path, receipt)
            report = VALIDATOR.validate_root(ROOT, external_receipt=receipt_path)
            self.assertFalse(report.external_receipt_binding_checked)
            self.assertTrue(
                any(
                    "must cover exactly RT-1..RT-18 once" in message
                    for message in issue_messages(report)
                )
            )

    def test_refresh_check_is_read_only_even_when_candidate_is_stale(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            copy_root = Path(temporary) / "candidate"
            shutil.copytree(
                ROOT,
                copy_root,
                ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "*.pyo"),
            )
            readme = copy_root / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8") + "\nsynthetic stale byte\n",
                encoding="utf-8",
                newline="\n",
            )
            before = {
                path.relative_to(copy_root).as_posix(): VALIDATOR.sha256(path)
                for path in copy_root.rglob("*")
                if path.is_file()
            }
            completed = subprocess.run(
                [sys.executable, "-B", "scripts/refresh_candidate_identity.py", "--check"],
                cwd=copy_root,
                text=True,
                capture_output=True,
                check=False,
            )
            after = {
                path.relative_to(copy_root).as_posix(): VALIDATOR.sha256(path)
                for path in copy_root.rglob("*")
                if path.is_file()
            }
            self.assertNotEqual(0, completed.returncode)
            self.assertEqual(before, after)


class ValidatorGuardTests(unittest.TestCase):
    def test_private_identifier_guard_uses_neutral_synthetic_sentinels(self) -> None:
        for sentinel in (
            "PRIVATE-CANDIDATE-001",
            "PRIVATE-AUTHORITY-OWNER",
            "PRIVATE-DECISION-007",
        ):
            self.assertIsNotNone(VALIDATOR.PRIVATE_ID_SENTINEL_PATTERN.search(sentinel))
        self.assertNotIn("ME-", VALIDATOR.PRIVATE_ID_SENTINEL_PATTERN.pattern)

    def test_force_fallback_is_explicit_nonconformance(self) -> None:
        report = VALIDATOR.ValidationReport()
        VALIDATOR.validate_json_instances(ROOT, report, force_fallback=True)
        self.assertEqual("DEGRADED_NOT_CONFORMANCE", report.schema_mode)
        self.assertFalse(report.ok)
        self.assertTrue(any(issue.code == "PAPP-SCHEMA-002" for issue in report.issues))

        fallback = VALIDATOR.ValidationReport()
        claim_schema = load_json("schemas/claim_ledger.schema.json")
        VALIDATOR.fallback_validate(
            ROOT / "examples" / "hostile" / "claim_ledger.json",
            {"project_id": "x", "claims": ["bad"]},
            claim_schema,
            ROOT,
            fallback,
        )
        route_schema = load_json("schemas/route_plan.schema.json")
        VALIDATOR.fallback_validate(
            ROOT / "examples" / "hostile" / "route_plan.json",
            {"project_id": "x", "routes": None},
            route_schema,
            ROOT,
            fallback,
        )
        self.assertGreaterEqual(sum(issue.code == "PAPP-SCHEMA-001" for issue in fallback.issues), 2)

    def test_private_windows_posix_unc_and_mounted_paths_are_rejected(self) -> None:
        text = "\n".join(
            [
                r"C:\\Users\\analyst\\private.txt",
                r"\\server\\share\\private.txt",
                "/home/analyst/private.txt",
                "/Users/analyst/private.txt",
                "/mnt/c/Users/analyst/private.txt",
            ]
        )
        issues = VALIDATOR.scan_text("hostile.md", text)
        self.assertGreaterEqual(sum(issue.code == "PAPP-PATH-001" for issue in issues), 5)

    def test_language_guard_is_json_field_and_heading_aware(self) -> None:
        forbidden = "finite replay proves an unbounded theorem"
        safe_json = VALIDATOR.scan_json_strings("safe.json", {"must_not_say": [forbidden]})
        unsafe_json = VALIDATOR.scan_json_strings("unsafe.json", {"public_text": forbidden})
        self.assertFalse(any(issue.code == "PAPP-LANGUAGE-001" for issue in safe_json))
        self.assertTrue(any(issue.code == "PAPP-LANGUAGE-001" for issue in unsafe_json))

        text = "## Avoid\nfinite replay proves an unbounded theorem\n## Claim\nfinite replay proves an unbounded theorem\n"
        issues = [issue for issue in VALIDATOR.scan_text("guard.md", text) if issue.code == "PAPP-LANGUAGE-001"]
        self.assertEqual(1, len(issues))
        self.assertIn("line 4", issues[0].message)

    def test_public_tree_rejects_lfs_pointer_replacement_character_and_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "pointer.bin").write_bytes(
                b"version https://git-lfs.github.com/spec/v1\n"
                b"oid sha256:0000000000000000000000000000000000000000000000000000000000000000\n"
                b"size 1\n"
            )
            (root / "replacement.txt").write_bytes(b"bad: \xef\xbf\xbd\n")
            (root / "secret.md").write_text(
                'api_key = "abcdefghijklmnop1234567890"\n',
                encoding="utf-8",
            )
            report = VALIDATOR.ValidationReport()
            VALIDATOR.scan_public_text(root, report)
            messages = issue_messages(report)
            self.assertTrue(any("Git LFS pointer" in message for message in messages))
            self.assertTrue(any("U+FFFD" in message for message in messages))
            self.assertTrue(any("secret-like" in message for message in messages))

    def test_safe_relative_path_rejects_escape_and_windows_separator(self) -> None:
        self.assertIsNone(VALIDATOR.safe_relative_path(ROOT, "../escape.txt"))
        self.assertIsNone(VALIDATOR.safe_relative_path(ROOT, r"examples\\escape.txt"))
        self.assertIsNotNone(VALIDATOR.safe_relative_path(ROOT, "examples/README.md"))


if __name__ == "__main__":
    unittest.main()
