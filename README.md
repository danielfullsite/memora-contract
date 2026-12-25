# Memora Contract 0.2

> **Part of [Memora Checks](https://github.com/danielfullsite/memora-checks)**, the canonical repository: README, examples, benchmark replay, issues and discussions live there. This repository holds the JSON Schemas the checks and receipts follow. Star and file issues on memora-checks so everything stays in one place.

Draft interchange format for paired retrieval checks. Each file under `schemas/` is a standalone JSON Schema 2020-12 document. Load the schema locally and validate UTF-8 JSON with unique keys. Schema validation checks structure. A verifier must also check ordering, labels, totals, policy and signatures.

| Schema | Meaning |
| --- | --- |
| project | Reference runs, zero-based baseline and critical indices, accuracy floor in percent and allowed regressions. |
| candidate | Ordered cases with expected and observed document IDs. Null means abstention. |
| report | Aggregate comparison. Accuracy and delta are fractions. |
| integrity-v1 | Ranked sources, required and forbidden IDs, abstention and anchor validity. |
| paired-receipt | One-based outcomes per question, optional private trace digests and recomputed totals. |
| receipt-v2 | Unsigned historical observation comparison with revision and artifact digests. |
| receipt-v3 | Ed25519 signature over a v2 or paired receipt. |
| attestation-v1 | Signed build approval with input digests and a validity window. |

## Install and test

The npm and Python distributions are both named `memora-contract`.
In Python use `from memora_contract import schema`.

In a checkout of this repository, use Node.js 22.13+ and Python 3.10+.
Run these commands in a fresh virtual environment. The test suite uses synthetic inputs.

```sh
python -m pip install '.[test]'
npm test
python -m unittest discover -s tests -v
```

From a separate project, install the release candidate with `npm install memora-contract@next`
or `python -m pip install memora-contract==0.2.0rc2`, or install a checkout with
`npm install /path/to/memora-contract` or `python -m pip install /path/to/memora-contract`.
Read the documents locally.

```js
import project from "memora-contract/schemas/project.schema.json" with { type: "json" };
console.log(project.title);
```

```python
from memora_contract import schema
print(schema("project")["title"])
```

Schema identifiers are stable names. Validation uses the bundled files.
The optional project field `telemetry_id` describes an import format only.
The package makes no network requests and records no usage.

## Verification

A v1 project stores 2–20 runs. A v2 project holds one reviewed run at index 0. Compare a separate candidate in the same case order. Reject missing or duplicate cases, changed reference labels or changed questions. Compare each observed ID with its expected ID. An unchanged correct answer is **kept**, a loss is a **regression**, a gain is a **fix**, and a persistent failure is **existing**.

PASS requires all three conditions.

- 100 × correct ≥ minAccuracy × total
- regressions ≤ maxRegressions
- criticalFailures = 0

A supplied evidence field contains exactly one property, `sha256`, with 64 lowercase hexadecimal characters. Hash the exact private artifact bytes. Keep those bytes out of the receipt. A verifier with access to the trace must recompute its digest. Omission of optional evidence makes no claim about trace provenance.

Use the normalized field order of the Memora Core reference implementation and compact UTF-8 JSON. For a v3 receipt, sign the schema identifier, a single NUL byte and the normalized payload. For an attestation, sign the identifier, a NUL byte and the normalized object without its signature. Pin the public key separately. Validate arithmetic and input hashes independently. Require a current attestation for the specific build. Reject unsigned evidence for authorization.

## Español

El paquete se llama `memora-contract` en npm y PyPI. En Python usa `from memora_contract import schema`.

Instala desde los registros con `npm install memora-contract@next` o
`python -m pip install memora-contract==0.2.0rc2`, o desde la copia local con
`npm install /ruta/a/memora-contract` o `python -m pip install /ruta/a/memora-contract`.
Las pruebas requieren el extra
`[test]` de Python. Los identificadores de esquema son nombres estables. Los
archivos se leen localmente. El campo opcional `telemetry_id` permite importar
proyectos. El paquete no registra actividad ni hace solicitudes de red.

Borrador para comparar resultados por pregunta. Los ocho esquemas se pueden validar sin conexión. La estructura es sólo la primera comprobación. Verifica el orden de los casos, las etiquetas esperadas, las sumas y la política. La versión 2 del proyecto acepta una referencia en el índice 0 y exige otra corrida como candidata.

Un resultado aprueba si alcanza el porcentaje mínimo, cumple el límite de regresiones y tiene cero fallos críticos. Las filas del comprobante se numeran desde 1. Si hay evidencia, conserva la traza en privado e incluye sólo su huella SHA-256. Verifica la firma con una clave de confianza y la vigencia de la autorización para la compilación concreta.

## Versioning and license / Versiones y licencia

Breaking changes require a new schema identifier. Version 1.0 requires two independent implementations. Los cambios incompatibles requieren un nuevo identificador. La versión 1.0 requiere dos implementaciones independientes.

Copyright 2026 Daniel Ramonfaur. Apache License 2.0. See LICENSE.
