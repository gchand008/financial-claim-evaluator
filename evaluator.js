(function (root) {
  "use strict";
  const names = ["entity", "concept", "basis", "start", "end", "unit", "accession", "locator", "amount", "scale"];
  function validDate(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value) || value.startsWith("0000")) return false;
    const date = new Date(value + "T00:00:00Z");
    return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === value;
  }
  function validate(record) {
    if (!record || typeof record !== "object" || Array.isArray(record) ||
        Object.keys(record).length !== names.length ||
        names.some(name => typeof record[name] !== "string" || record[name].length > 200)) {
      throw new Error("Each record must contain all expected fields.");
    }
    for (const name of ["entity", "concept", "basis", "unit", "accession", "locator"]) {
      if (!record[name] || record[name] !== record[name].trim()) throw new Error("Complete all context fields without surrounding spaces.");
    }
    if (!validDate(record.end) || (record.start && (!validDate(record.start) || record.start > record.end))) {
      throw new Error("Check the reporting dates.");
    }
    if (!/^-?\d{1,60}(?:\.\d{1,30})?$/.test(record.amount)) {
      throw new Error("Use a decimal amount with at most 60 integer and 30 fractional digits.");
    }
    if (!["0", "3", "6", "9"].includes(record.scale)) throw new Error("Scale must be 0, 3, 6, or 9.");
    return record;
  }
  function normalize(record) {
    const negative = record.amount.startsWith("-");
    const parts = (negative ? record.amount.slice(1) : record.amount).split(".");
    const fraction = parts[1] || "";
    let coefficient = BigInt(parts[0] + fraction);
    if (negative) coefficient = -coefficient;
    let exponent = Number(record.scale) - fraction.length;
    if (coefficient === 0n) return "0";
    while (coefficient % 10n === 0n) {
      coefficient /= 10n;
      exponent += 1;
    }
    return coefficient.toString() + "e" + exponent;
  }
  function compare(claim, evidence) {
    validate(claim);
    if (!Array.isArray(evidence) || evidence.length > 10) throw new Error("Provide at most ten evidence records.");
    evidence.forEach(validate);
    const cited = evidence.filter(item => item.accession === claim.accession && item.locator === claim.locator);
    if (!cited.length) return {status: "missing_evidence", reason: "The exact accession and locator were not supplied."};
    const context = ["entity", "concept", "basis", "start", "end", "unit"];
    const comparable = cited.filter(item => context.every(name => item[name] === claim[name]));
    if (!comparable.length) return {status: "incomparable", reason: "Cited evidence has a different financial context."};
    const amounts = new Set(comparable.map(normalize));
    if (amounts.size > 1) return {status: "conflicting_evidence", reason: "Comparable cited facts have different amounts."};
    if (!amounts.has(normalize(claim))) return {status: "contradicted", reason: "The comparable cited amount differs from the claim."};
    return {status: "supported", reason: "The comparable cited amount matches exactly."};
  }
  root.financialCompare = compare;
  if (typeof module !== "undefined") module.exports = {compare};
})(typeof globalThis !== "undefined" ? globalThis : window);
