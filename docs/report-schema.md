# Report JSON Schema v1

The committed structural schema is [suite-report-v1.schema.json](../schemas/suite-report-v1.schema.json).
Generate it from the repository root after installing the package:

```sh
python tools/export_report_schema.py
```

The exporter uses `SuiteReport.model_json_schema()` in Pydantic's default validation mode.
It writes sorted, indented UTF-8 JSON with LF newlines and a final newline. No timestamps,
paths, run data or fixtures are included. Git attributes preserve LF schema bytes on Windows checkouts. Local `$ref` definitions are self-contained.
Use the development environment to regenerate and run tests; dependency versions can change
Pydantic's generated formatting/structure, so review artifact changes after dependency updates.

This artifact describes structural constraints; it does not replace `SuiteReport.model_validate`
or runner validation. In particular, Python validators enforce count consistency, case/check ID
uniqueness, aggregate ERROR > FAIL > PASS consistency, exact schema-version typing (including
boolean rejection), finite numbers and restricted numeric/boolean evidence. These restrictions
are not all expressible in the exported schema. `schema_version` has a default and is therefore
not required by the exported validation schema, although runner-generated reports include it.

The tests verify byte-for-byte export fidelity, local references, required fields/status enums,
and model acceptance/rejection of representative reports. They do not claim independent JSON
Schema validator conformance. No validator dependency or runtime behavior change is introduced.
