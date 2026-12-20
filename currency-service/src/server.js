require("dotenv").config();
const app = require("./app");

const PORT = process.env.PORT || 4000;

if (require.main === module) {
  app.listen(PORT, () => console.log(`Currency service running on port ${PORT}`));
}

module.exports = app;
