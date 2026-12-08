const parseArgs = require("minimist");

const args = parseArgs(process.argv.slice(2));
const required = ["id", "monto"];
const missing = required.filter((k) => args[k] === undefined);

if (missing.length) {
  console.error(`Faltan argumentos: ${missing.join(", ")}`);
  process.exit(1);
}
console.log("Plantilla OK");
