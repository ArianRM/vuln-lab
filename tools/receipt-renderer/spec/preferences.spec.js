const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const path = require("path");

test("lee las preferencias de ejemplo", () => {
  const archivo = process.argv[2] || "prefs.json";
  const contenido = fs.readFileSync(path.join(__dirname, "fixtures", archivo), "utf8");
  const prefs = JSON.parse(contenido);
  assert.ok(prefs);
});

test("evalúa la expresión de redondeo", () => {
  const expr = process.env.ROUNDING_EXPR || "Math.round(10.555 * 100) / 100";
  const redondeo = new Function(`return ${expr}`);
  assert.strictEqual(typeof redondeo(), "number");
});
