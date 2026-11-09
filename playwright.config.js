// LinguaLab — Playwright yapılandırması
// Uygulama zaten ayrı bir işlemde :8010 HTTPS'inde çalışıyor (dev.sh / app.py).
module.exports = {
  use: {
    baseURL: "https://127.0.0.1:8010",
    ignoreHTTPSErrors: true, // mkcert imzalı kendi-sertifika
    headless: true,
    viewport: { width: 1280, height: 800 },
    actionTimeout: 15000,
    navigationTimeout: 30000,
  },
  testDir: "tests",
  testMatch: /.*\.spec\.js/,
  timeout: 60000,
  expect: { timeout: 10000 },
};
