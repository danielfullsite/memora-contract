"""Validate synthetic protocol examples with no network access."""
import base64
from copy import deepcopy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator
from memora_contract import schema


def examples():
    digest = "a" * 64
    signature = base64.b64encode(bytes(64)).decode("ascii")  # Only a shape check.
    counts = dict(correct=1, answerable=1, hits=1, rejected=0, accuracy=1)
    cases = [dict(question="item", actual="v2", expected="v2")]
    totals = dict(unexpectedSource=0, missingSource=0, wrongSource=0)
    legacy = dict(
        schema="memora-autopilot-case-v2", status="PASS",
        gitBinding=dict(version=1, revision="1" * 40, baseRevision="2" * 40,
                        runnerSha256=digest, workerSha256=digest),
        baseObservationsSha256=digest, observationsSha256=digest,
        total=1, passed=1, newRegressions=0, stillFailing=0, recovered=0,
        baseComparison=dict(total=1, passedBefore=1, lost=0, recovered=0, stillFailing=0,
                            relapses=0, appended=0, appendedFailed=0),
        failureTypes=totals,
        summary=dict(total=1, passed=1, expectedNull=0, lost=0, relapses=0, **totals),
    )
    return {
        "report": dict(passed=True, total=1, baseline=counts, candidate=counts,
                       fixes=0, regressions=0, unchanged=1, delta=0, pValue=1,
                       maxRegressions=0, minAccuracy=90),
        "candidate": [dict(cases[0], evidence={"sha256": digest})],
        "project": dict(
            format="memora-project", version=2,
            project=dict(id="11111111-1111-4111-8111-111111111111", name="example",
                         baseline=0, critical=[0], minAccuracy=90, maxRegressions=0,
                         runs=[dict(label="first", cases=cases)]),
        ),
        "integrity-v1": dict(version=1, k=2, cases=[
            dict(id="item", required=["v2"], forbidden=["v1"], before=["v2"], after=["v2"])]),
        "paired-receipt": dict(
            schema="memora.paired.v1", status="PASS", minAccuracy=90,
            maxRegressions=0, accuracyPassed=True, total=1, baselineCorrect=1,
            correct=1, regressions=0, fixes=0, criticalFailures=0,
            cases=[dict(number=1, before=True, after=True, change="kept", critical=True,
                        evidence={"sha256": digest})],
        ),
        "receipt-v2": legacy,
        "receipt-v3": dict(schema="memora-autopilot-case-v3", payload=legacy, signature=signature),
        "attestation-v1": dict(
            schema="memora.ci.attestation.v1", decision="PASS", build=digest,
            registrySha256=digest, releaseSha256=digest, answersSha256=digest,
            observedAt=1, issuedAt=2, expiresAt=3, signature=signature),
    }


class ProtocolTests(unittest.TestCase):
    def test_complete_schema_set(self):
        docs = Path(__file__).resolve().parents[1] / "schemas"
        fixtures = examples()
        self.assertEqual(len(fixtures), 8)
        self.assertEqual(set(docs.glob("*.schema.json")),
                         {docs / (name + ".schema.json") for name in fixtures})
        for name, example in fixtures.items():
            with self.subTest(name=name):
                spec = schema(name)
                self.assertEqual(spec, json.loads((docs / (name + ".schema.json")).read_text()))
                Draft202012Validator.check_schema(spec)
                validator = Draft202012Validator(spec)
                validator.validate(example)
                modified = deepcopy(example)
                target = modified[0] if isinstance(modified, list) else modified
                target["extra"] = True
                self.assertFalse(validator.is_valid(modified))
                self.assertFalse(validator.is_valid([] if isinstance(example, list) else {}))

    def test_single_run(self):
        ref = examples()["project"]
        validator = Draft202012Validator(schema("project"))
        self.assertFalse(validator.is_valid(dict(ref, version=1)))
        ref["project"]["baseline"] = 1
        self.assertFalse(validator.is_valid(ref))
        ref["project"]["runs"].append(dict(ref["project"]["runs"][0], label="second"))
        ref["project"]["baseline"] = 0
        self.assertFalse(validator.is_valid(ref))
        validator.validate(dict(ref, version=1))

    def test_evidence_is_optional_and_private(self):
        for name in ("candidate", "paired-receipt"):
            doc = examples()[name]
            validator = Draft202012Validator(schema(name))
            row = doc[0] if name == "candidate" else doc["cases"][0]
            del row["evidence"]
            validator.validate(doc)
            for bad in ({"sha256": "a" * 64, "raw": "text"}, {"sha256": "short"}, None):
                row["evidence"] = bad
                self.assertFalse(validator.is_valid(doc))

    def test_signed_variants(self):
        signed = examples()["receipt-v3"]
        validator = Draft202012Validator(schema("receipt-v3"))
        signed["payload"] = examples()["paired-receipt"]
        validator.validate(signed)
        signed["signature"] = "invalid"
        self.assertFalse(validator.is_valid(signed))

    def test_abstention(self):
        src = examples()["integrity-v1"]
        validator = Draft202012Validator(schema("integrity-v1"))
        row = src["cases"][0]
        row.update(abstain=True, after=[])
        self.assertFalse(validator.is_valid(src))
        row["required"] = []
        validator.validate(src)

    def test_safe_lookup(self):
        for bad in ("", "/project", "../project", "absent", None):
            with self.assertRaises(ValueError):
                schema(bad)
