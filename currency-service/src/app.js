const express = require("express");
const cors = require("cors");
const { getRates, convert } = require("./rateService");

const app = express();
app.use(cors({ origin: ["http://localhost:5500", "http://127.0.0.1:5500"] }));
app.use(express.json());

app.get("/health", (req, res) => res.json({ status: "ok" }));

app.get("/rates", async (req, res, next) => {
  try {
    const base = req.query.base || "USD";
    res.json(await getRates(base));
  } catch (err) {
    next(err);
  }
});

app.get("/convert", async (req, res, next) => {
  try {
    const amount = Number(req.query.amount);
    const from = req.query.from || "USD";
    const to = req.query.to || "INR";

    if (!Number.isFinite(amount) || amount < 0) {
      return res.status(400).json({ error: "amount valid number hona chahiye." });
    }
    res.json(await convert(amount, from, to));
  } catch (err) {
    next(err);
  }
});

// Central error handler
app.use((err, req, res, next) => {
  const status = err.status || 500;
  res.status(status).json({ error: err.message || "Server error" });
});

module.exports = app;
