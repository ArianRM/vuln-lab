const test = require("node:test");
const assert = require("node:assert");
const { execSync } = require("child_process");

const RENDERER_TOKEN = "renderer-test-token-8e2c4a9f1d7b3065";

test("genera una constancia válida", () => {
  const id = process.env.RECEIPT_ID || "1";
  const salida = execSync(`node tools/receipt-renderer/check.js --id ${id} --monto 10`, {
    env: { ...process.env, RENDERER_TOKEN },
  }).toString();
  assert.match(salida, /Plantilla OK/);
});
