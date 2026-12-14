const fields = [
  ["entity", "Entity ID", "entity:example"],
  ["concept", "Concept ID", "us-gaap:OperatingIncomeLoss"],
  ["basis", "Accounting basis", "US-GAAP"],
  ["start", "Period start (optional)", "2025-01-01"],
  ["end", "Period end", "2025-12-31"],
  ["unit", "Unit", "USD"],
  ["accession", "Filing accession", "synthetic:filing-a"],
  ["locator", "Fact locator", "statement:operating-income"],
  ["amount", "Amount", "1.25"],
  ["scale", "Scale", "6"]
];
for (const group of ["claim", "evidence"]) {
  const container = document.getElementById(group + "-fields");
  for (const [name, labelText, value] of fields) {
    const label = document.createElement("label");
    label.textContent = labelText;
    const input = document.createElement("input");
    input.name = group + "-" + name;
    input.value = group === "evidence" && name === "amount" ? "1250000" : value;
    if (group === "evidence" && name === "scale") input.value = "0";
    if (name === "start" || name === "end") input.type = "date";
    if (name !== "start") input.required = true;
    label.append(input);
    container.append(label);
  }
}
document.getElementById("comparison").addEventListener("submit", (event) => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const record = (group) => Object.fromEntries(fields.map(([name]) => [name, form.get(group + "-" + name)]));
  const result = document.getElementById("result");
  try {
    const data = financialCompare(record("claim"), [record("evidence")]);
    result.textContent = data.status.replaceAll("_", " ") + " ? " + data.reason;
  } catch (error) {
    result.textContent = error.message;
  }
});
