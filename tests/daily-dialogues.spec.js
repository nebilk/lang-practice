import { test, expect } from "@playwright/test";

test("Günlük Diyaloglar: senaryolar, satırlar, dinleme ve ilerleme", async ({ page }) => {
  // 1. Açışta kimlik doğrulama ekranı
  await page.goto("/");
  await expect(page.locator("#authScreen")).toBeVisible();

  // 2. Yeni kullanıcı kaydı
  await page.click('button[data-mode="register"]');
  await page.fill("#authUsername", "pwddaily");
  await page.fill("#authPassword", "Playwright1!");
  await page.click("#authSubmit");

  // 3. Uygulama kabuğu açıldı
  await expect(page.locator("#app")).toBeVisible();
  await expect(page.locator("#authScreen")).toBeHidden();

  // 4. Yan menüden "Günlük Diyaloglar" seç
  await page.click('.nav-item[data-view="daily-dialogues"]');

  // 5. Altı senaryo bandı render edilmeli (aynı kategoriler: Günlük Cümleler ile)
  await page.waitForSelector("#ddBands");
  const bands = page.locator(".dd-band");
  await expect(bands).toHaveCount(6);
  await expect(page.locator(".dd-band").filter({ hasText: "Sokakta" })).toBeVisible();
  await expect(page.locator(".dd-band").filter({ hasText: "İş Yeri" })).toBeVisible();
  await expect(page.locator(".dd-band").filter({ hasText: "Yemek Siparişi" })).toBeVisible();
  await expect(page.locator(".dd-band").filter({ hasText: "Ulaşım" })).toBeVisible();
  await expect(page.locator(".dd-band").filter({ hasText: "Günlük Yaşam" })).toBeVisible();
  await expect(page.locator(".dd-band").filter({ hasText: "Günlük Konuşmalar" })).toBeVisible();

  // 6. "Sokakta" senaryosunu aç
  await page.locator(".dd-band").filter({ hasText: "Sokakta" }).click();
  await page.waitForSelector("#ddPanel");
  await expect(page.locator("#ddPanel")).toBeVisible();
  await expect(page.locator("#ddScenarioTitle")).toHaveText("Sokakta");

  // 7. Diyalog satırları render edilmeli: A/B konuşmacı, CEFR etiketi, Türkçe çeviri, Dinle düğmesi
  await page.waitForSelector(".dd-line");
  const lines = page.locator(".dd-line");
  await expect(lines).toHaveCount(8);
  const first = lines.first();
  await expect(first.locator(".dd-speaker")).toBeVisible();
  await expect(first.locator(".dd-cefr")).toBeVisible();
  await expect(first.locator(".dd-tr")).toContainText("Türkçe:");
  await expect(first.locator(".dd-speak")).toBeVisible();

  // 8. "Dinle" (TTS) düğmesine bas (ses isteği başarısız olmamalı)
  await first.locator(".dd-speak").click();

  // 9. "Bildiğim" toggle ile satırı işaretle
  await first.locator(".dd-toggle").click();

  // 10. İlerleme panelinde öğrenilen sayısı 1 olmalı
  await expect(page.locator("#ddStatLearned")).toHaveText("1");
});
