import { chromium } from "/opt/node22/lib/node_modules/playwright/index.mjs";
import { installMock, stopSseServer } from "./mock-api.mjs";
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, locale: "fr-FR", timezoneId: "Europe/Paris" });
await installMock(ctx, { scene: process.argv[2] || "canvas" });
await ctx.addInitScript(() => {
  localStorage.setItem("alice_session", JSON.stringify({ token: "demo", expires_at: "2099-01-01T00:00:00Z", email: "camille.martin@exemple.fr" }));
  localStorage.setItem("candidate_id", "demo-cand"); localStorage.setItem("candidate_email", "camille.martin@exemple.fr"); localStorage.setItem("candidate_name", "Camille");
  document.addEventListener("DOMContentLoaded", () => { const s = document.createElement("style"); s.textContent = "nextjs-portal{display:none!important}"; document.head.appendChild(s); });
});
const p = await ctx.newPage();
await p.goto("http://localhost:3100/dashboard"); await p.waitForTimeout(6000);
await p.screenshot({ path: "/tmp/claude-0/s/313037314181/scratchpad/s16_" + (process.argv[2] || "canvas") + ".png" });
await b.close(); stopSseServer();
