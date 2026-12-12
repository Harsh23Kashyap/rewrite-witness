import fs from "node:fs";
import assert from "node:assert/strict";
import {
  methods,
  filtered,
  reviewPacket,
  parseCsv,
  stateOf,
} from "../website/engine.mjs";
const data = JSON.parse(
  fs.readFileSync(new URL("../website/evidence.json", import.meta.url)),
);
let states = 0;
for (const item of data.cases)
  for (const method of methods) {
    const packet = reviewPacket(item, method, "A review note", data.scope);
    assert.equal(packet.case_id, item.id);
    assert.deepEqual(
      packet.result,
      item.result.methods?.[method] || item.result,
    );
    assert(!("private_sql" in packet));
    states++;
  }
for (const [name, total] of [
  ["control", 10],
  ["join", 150],
  ["sdss", 250],
  ["sqlshare", 250],
])
  assert.equal(filtered(data.cases, { collection: name }).length, total);
for (const method of methods)
  for (const state of ["witness", "unresolved", "outside_prepared_scope"])
    assert.equal(
      filtered(data.cases, { method, state }).length,
      data.cases.filter((c) => stateOf(c, method) === state).length,
    );
assert.deepEqual(parseCsv('a,b\r\n"x,y","a""b"\r\n'), [
  ["a", "b"],
  ["x,y", 'a"b'],
]);
assert.deepEqual(parseCsv('\uFEFFa,b\n"x\ny",z'), [
  ["a", "b"],
  ["x\ny", "z"],
]);
assert.throws(() => parseCsv('"unfinished'));
console.log(
  `${states} review packet states, all collection/state filters and CSV quoting checks pass`,
);
