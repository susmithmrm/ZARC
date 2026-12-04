const query = document.querySelector("#query");
const scope = document.querySelector("#scope");
const count = document.querySelector("#count");
const records = [...document.querySelectorAll(".requirement")].map((element) => ({
  element,
  scope: element.dataset.scope,
  text: element.textContent.toLowerCase(),
}));

function filterRequirements() {
  const terms = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let visible = 0;
  for (const record of records) {
    const matchesScope = scope.value === "" || record.scope === scope.value;
    const matchesQuery = terms.every((term) => record.text.includes(term));
    record.element.hidden = !(matchesScope && matchesQuery);
    if (!record.element.hidden) visible += 1;
  }
  count.textContent = visible === 0
    ? "No requirements match these filters."
    : `${visible} of ${records.length} requirements`;
}

document.querySelector(".filters").hidden = false;
query.addEventListener("input", filterRequirements);
scope.addEventListener("change", filterRequirements);
