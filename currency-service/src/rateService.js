const axios = require("axios");

const BASE_URL = "https://api.frankfurter.app";
const CACHE_TTL_MS = 60 * 60 * 1000; // 1 hour

const cache = new Map();

async function getRates(base = "USD") {
  const key = base.toUpperCase();
  const cached = cache.get(key);

  if (cached && Date.now() - cached.timestamp < CACHE_TTL_MS) {
    return cached.data;
  }

  const response = await axios.get(`${BASE_URL}/latest`, {
    params: { from: key },
    timeout: 5000,
  });

  const data = {
    base: response.data.base,
    date: response.data.date,
    rates: response.data.rates,
  };

  cache.set(key, { data, timestamp: Date.now() });
  return data;
}

async function convert(amount, from, to) {
  const rates = await getRates(from);
  const rate = rates.rates[to.toUpperCase()];
  if (!rate) {
    const err = new Error(`Currency ${to} supported nahi hai.`);
    err.status = 400;
    throw err;
  }
  return {
    amount,
    from: from.toUpperCase(),
    to: to.toUpperCase(),
    rate,
    converted: Number((amount * rate).toFixed(2)),
    date: rates.date,
  };
}

module.exports = { getRates, convert, _cache: cache };
