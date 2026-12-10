// Public HTTPS terminates at the hosting provider. Both apps share one origin.
import { createServer } from "node:http";
import { fileURLToPath } from "node:url";
import next from "next";

const publicUrl = new URL(process.env.PUBLIC_ORIGIN || process.env.RENDER_EXTERNAL_URL);
if (publicUrl.protocol !== "https:" || publicUrl.href !== publicUrl.origin + "/") {
  throw new Error("Set PUBLIC_ORIGIN to the HTTPS origin of this service.");
}
if (process.env.STRIPE_SECRET_KEY && !process.env.STRIPE_SECRET_KEY.startsWith("sk_test_")) {
  throw new Error("The AERIS demo requires a Stripe sandbox secret key.");
}
const port = Number(process.env.PORT || 10000);
const webDir = fileURLToPath(new URL("../", import.meta.url));
process.chdir(fileURLToPath(new URL("../../backend/", import.meta.url)));
Object.assign(process.env, {
  APP_ORIGIN: publicUrl.origin,
  WEB_APP_ORIGIN: publicUrl.origin,
  CORS_ORIGINS: publicUrl.origin,
  AERIS_API_BASE_URL: publicUrl.origin + "/api",
});

const { createApp } = await import("../../backend/dist/bootstrap.js");
const { Db } = await import("../../backend/dist/database.js");
const { app } = await createApp();
const database = app.get(Db).connection;
const api = app.getHttpAdapter().getInstance();
api.set("trust proxy", 1);
const website = next({ dev: false, dir: webDir, hostname: publicUrl.hostname, port });
await website.prepare();
const renderPage = website.getRequestHandler();
const server = createServer((request, response) => {
  const path = request.url.split("?", 1)[0];
  if (path === "/_ready") {
    response.writeHead(database.readyState === 1 ? 200 : 503, { "Cache-Control": "no-store" });
    response.end();
    return;
  }
  if (path === "/api" || path.startsWith("/api/")) {
    api(request, response);
    return;
  }
  renderPage(request, response).catch(() => {
    if (!response.headersSent) response.writeHead(500);
    response.end();
  });
});
server.listen(port, "0.0.0.0", () => console.log("AERIS ready at " + publicUrl.origin));
async function shutdown() {
  server.close(async () => {
    await app.close();
    await website.close();
  });
}
process.once("SIGTERM", shutdown);
process.once("SIGINT", shutdown);
