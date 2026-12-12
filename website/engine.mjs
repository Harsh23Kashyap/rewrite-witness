export const methods = ["generic", "predicate", "boundary"];
export const methodNames = {
  generic: "Generic",
  predicate: "Predicate-aware",
  boundary: "Targeted",
};
export function stateOf(item, method) {
  return item.result.methods?.[method]?.state || "outside_prepared_scope";
}
export function filtered(
  cases,
  { query = "", collection = "all", state = "all", method = "boundary" } = {},
) {
  const needle = query.trim().toLowerCase();
  return cases.filter(
    (item) =>
      (collection === "all" || item.id.startsWith(collection + ":")) &&
      (state === "all" || stateOf(item, method) === state) &&
      `${item.id} ${item.source_transformation || ""}`
        .toLowerCase()
        .includes(needle),
  );
}
export function reviewPacket(item, method, notes, scope) {
  return {
    format: "rewrite-witness-review-v1",
    case_id: item.id,
    method,
    source_file: item.source_file || null,
    source_row: item.source_row || null,
    source_file_sha256: item.source_file_sha256 || null,
    pair_sha256: item.pair_sha256 || null,
    contract_sha256: item.contract_sha256 || null,
    contract: item.contract || null,
    authored_sql: item.authored_sql || null,
    result: item.result.methods?.[method] || item.result,
    notes,
    scope,
  };
}

export function parseCsv(text) {
  const rows = [];
  let row = [],
    cell = "",
    quoted = false;
  text = text.replace(/^\uFEFF/, "");
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (c === '"') {
      if (quoted && text[i + 1] === '"') {
        cell += '"';
        i++;
      } else quoted = !quoted;
    } else if (c === "," && !quoted) {
      row.push(cell);
      cell = "";
    } else if ((c === "\n" || c === "\r") && !quoted) {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(cell);
      rows.push(row);
      row = [];
      cell = "";
    } else cell += c;
  }
  if (quoted) throw new Error("Unclosed CSV quote");
  if (row.length || cell) {
    row.push(cell);
    rows.push(row);
  }
  return rows;
}
export function caseTitle(item) {
  return (item.source_transformation || item.id.replace("control:", ""))
    .replaceAll("_", " ")
    .replace(/\b\w/g, (x) => x.toUpperCase());
}
