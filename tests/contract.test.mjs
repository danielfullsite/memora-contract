import { test } from "node:test";
import assert from "node:assert/strict";
import { generateKeyPairSync, sign, verify } from "node:crypto";
import { readFileSync } from "node:fs";

const names = [
  "attestation-v1", "candidate", "integrity-v1", "paired-receipt",
  "project", "receipt-v2", "receipt-v3", "report",
];

function resolveSchema(name) {
  const path = import.meta.resolve("memora-contract/schemas/" + name + ".schema.json");
  return JSON.parse(readFileSync(new URL(path), "utf8"));
}

for (const name of names) {
  test("local schema / " + name, () => {
    const doc = resolveSchema(name);
    assert.ok(doc.$id.endsWith("/" + name + ".schema.json"));
    assert.ok(doc.$schema.endsWith("/draft/2020-12/schema"));
    assert.ok(["object", "array"].includes(doc.type));
    if (doc.type === "object") assert.equal(doc.additionalProperties, false);
    JSON.stringify(doc, (field, value) => {
      if (field === "$ref") {
        assert.ok(value.startsWith("#/$defs/"));
        assert.ok(Object.hasOwn(doc.$defs, value.slice(8)));
      }
      return value;
    });
  });
}

test("the signed payload uses the exact public receipt shapes", () => {
  const { legacy, paired } = resolveSchema("receipt-v3").$defs;
  for (const [name, shape] of [["receipt-v2", legacy], ["paired-receipt", paired]]) {
    const { $id, $schema, title, ...standalone } = resolveSchema(name);
    assert.deepEqual(shape, standalone);
  }
});

for (const name of ["attestation-v1", "receipt-v3"]) {
  test("signed domain and byte binding / " + name, () => {
    const spec = resolveSchema(name);
    const id = spec.properties.schema.const;
    const { privateKey, publicKey } = generateKeyPairSync("ed25519");
    const bytes = (domain, body) => Buffer.from(domain + "\0" + JSON.stringify(body));
    const body = { count: 1 };
    const signature = sign(null, bytes(id, body), privateKey);
    assert.match(signature.toString("base64"), new RegExp(spec.properties.signature.pattern));
    assert.equal(verify(null, bytes(id, body), publicKey, signature), true);
    assert.equal(verify(null, bytes(id + "-other", body), publicKey, signature), false);
    assert.equal(verify(null, bytes(id, { count: 2 }), publicKey, signature), false);
  });
}
