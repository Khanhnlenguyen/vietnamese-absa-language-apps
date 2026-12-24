// So sánh xác suất của docs/model.js với kết quả do Python ghi lại.
const path = require("path");
const docs = path.join(__dirname, "..", "docs");
const ABSA = require(path.join(docs, "model.js"));
require(path.join(docs, "weights.js"));
const cases = require("./fixtures/parity.json");

const model = ABSA.load(globalThis.ABSA_WEIGHTS);
let worst = 0;
for (const c of cases) {
  model.predict(c.text).aspects.forEach((a, i) => {
    a.proba.forEach((p, k) => (worst = Math.max(worst, Math.abs(p - c.proba[i][k]))));
    if (a.mentioned !== !c.proba[i].every((p) => p <= c.proba[i][0])) throw new Error(`khác quyết định "có nhắc tới": ${c.text}`);
  });
}
console.log(`${cases.length} câu, sai khác lớn nhất ${worst.toExponential(2)}`);
process.exit(worst < 1e-3 ? 0 : 1);
