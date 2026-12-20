const request = require("supertest");
const app = require("../src/app");

jest.mock("../src/rateService", () => ({
  getRates: jest.fn(),
  convert: jest.fn(),
}));

const { convert } = require("../src/rateService");

describe("GET /health", () => {
  it("returns ok", async () => {
    const res = await request(app).get("/health");
    expect(res.statusCode).toBe(200);
    expect(res.body.status).toBe("ok");
  });
});

describe("GET /convert", () => {
  it("returns converted amount", async () => {
    convert.mockResolvedValue({ amount: 100, to: "INR", converted: 8300 });
    const res = await request(app).get("/convert?amount=100&from=USD&to=INR");
    expect(res.statusCode).toBe(200);
    expect(res.body.converted).toBe(8300);
  });

  it("rejects invalid amount", async () => {
    const res = await request(app).get("/convert?amount=abc&from=USD&to=INR");
    expect(res.statusCode).toBe(400);
  });
});
