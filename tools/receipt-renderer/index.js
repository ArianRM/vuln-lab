const express = require("express");
const _ = require("lodash");

const app = express();
app.use(express.json());

const BASE_TEMPLATE =
  "<h1>Constancia Chaski</h1><p>Operación <%= id %></p><p>Monto: S/ <%= monto %></p>";

app.post("/render", (req, res) => {
  const layout = req.body.layout || BASE_TEMPLATE;
  const options = { variable: req.body.variable };
  const compiled = _.template(layout, options);
  res.type("html").send(compiled(req.body.datos || {}));
});

app.post("/preferencias", (req, res) => {
  const prefs = {};
  _.merge(prefs, req.body);
  res.json({ ok: true, prefs });
});

app.listen(process.env.PORT || 4000, () => {
  console.log("receipt-renderer escuchando");
});
