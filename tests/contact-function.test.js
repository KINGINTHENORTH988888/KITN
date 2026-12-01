import test from "node:test";
import assert from "node:assert/strict";
import { onRequestPost } from "../functions/api/contact.js";

const origin = "https://preview.kitn.pages.dev";
const configuredEnv = () => ({
  CONTACT_TO: "inbox@example.test",
  CONTACT_FROM: "KITN <contact@example.test>",
  RESEND_API_KEY: "test-key",
  CONTACT_RATE_LIMIT: {
    async get() { return null; },
    async put() {}
  }
});
const requestFor = (payload) => new Request(origin + "/api/contact", {
  method: "POST",
  headers: { Origin: origin, "Content-Type": "application/json", "CF-Connecting-IP": "192.0.2.10" },
  body: JSON.stringify(payload)
});
const validPayload = () => ({
  name: "Visiteur",
  email: "visitor@example.com",
  reason: "suggestion",
  message: "Voici une suggestion suffisamment détaillée.",
  website: "",
  startedAt: Date.now() - 4000
});

test("le formulaire refuse l’envoi tant que le service e-mail et le KV ne sont pas configurés", async () => {
  const response = await onRequestPost({ request: requestFor(validPayload()), env: {} });
  assert.equal(response.status, 503);
  assert.equal((await response.json()).ok, undefined);
});

test("le formulaire rejette une origine externe", async () => {
  const request = new Request("https://attacker.example/api/contact", {
    method: "POST",
    headers: { Origin: "https://attacker.example", "Content-Type": "application/json" },
    body: JSON.stringify(validPayload())
  });
  const response = await onRequestPost({ request, env: configuredEnv() });
  assert.equal(response.status, 403);
});

test("le formulaire rejette les charges JSON qui ne sont pas des objets", async () => {
  const request = new Request(origin + "/api/contact", {
    method: "POST",
    headers: { Origin: origin, "Content-Type": "application/json" },
    body: "null"
  });
  const response = await onRequestPost({ request, env: configuredEnv() });
  assert.equal(response.status, 400);
});

test("le formulaire bloque le honeypot anti-spam", async () => {
  const payload = validPayload();
  payload.website = "spam";
  const response = await onRequestPost({ request: requestFor(payload), env: configuredEnv() });
  assert.equal(response.status, 400);
});

test("le formulaire valide l’e-mail, le motif et le délai minimal de saisie", async () => {
  const payload = validPayload();
  payload.email = "not-an-email";
  const response = await onRequestPost({ request: requestFor(payload), env: configuredEnv() });
  assert.equal(response.status, 400);
  const tooFast = validPayload();
  tooFast.startedAt = Date.now() - 100;
  const fastResponse = await onRequestPost({ request: requestFor(tooFast), env: configuredEnv() });
  assert.equal(fastResponse.status, 400);
});

test("le formulaire ne confirme qu’après acceptation effective par Resend", async () => {
  const originalFetch = globalThis.fetch;
  let sent;
  globalThis.fetch = async (url, options) => {
    assert.equal(url, "https://api.resend.com/emails");
    sent = JSON.parse(options.body);
    return new Response(JSON.stringify({ id: "mail_123" }), { status: 200 });
  };
  try {
    const response = await onRequestPost({ request: requestFor(validPayload()), env: configuredEnv() });
    assert.equal(response.status, 200);
    assert.deepEqual(await response.json(), { ok: true });
    assert.equal(sent.to[0], "inbox@example.test");
    assert.equal(sent.reply_to, "visitor@example.com");
    assert.match(sent.text, /suggestion suffisamment détaillée/);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("un refus du fournisseur e-mail ne produit jamais de confirmation", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => new Response("provider error", { status: 401 });
  try {
    const response = await onRequestPost({ request: requestFor(validPayload()), env: configuredEnv() });
    assert.equal(response.status, 502);
    assert.equal((await response.json()).ok, undefined);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("le quota anti-spam limite les demandes à cinq par heure", async () => {
  const env = configuredEnv();
  env.CONTACT_RATE_LIMIT.get = async () => JSON.stringify(Array.from({ length: 5 }, () => Date.now() - 1000));
  const response = await onRequestPost({ request: requestFor(validPayload()), env });
  assert.equal(response.status, 429);
});
