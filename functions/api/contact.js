const ALLOWED_REASONS = new Set(["suggestion", "error", "complaint", "copyright", "other"]);
const WINDOW_SECONDS = 60 * 60;
const MAX_REQUEST_BYTES = 12_000;
const MAX_PER_WINDOW = 5;

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }
  });
}

function clean(value, max) {
  return String(value ?? "").trim().slice(0, max);
}

function validEmail(value) {
  return value.length <= 254 && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value);
}

async function hash(value) {
  const bytes = new TextEncoder().encode(value);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

function originAllowed(request, env) {
  const origin = request.headers.get("Origin");
  if (!origin) return false;
  let parsed;
  try { parsed = new URL(origin); } catch { return false; }
  if (parsed.protocol !== "https:" && parsed.hostname !== "localhost" && parsed.hostname !== "127.0.0.1") return false;
  const configured = String(env.CONTACT_ALLOWED_ORIGIN || "https://kitn.pages.dev")
    .split(",").map((item) => item.trim()).filter(Boolean);
  return configured.includes(parsed.origin)
    || (parsed.protocol === "https:" && (parsed.hostname === "kitn.pages.dev" || parsed.hostname.endsWith(".kitn.pages.dev")));
}

async function checkRateLimit(request, env) {
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  const key = "contact:" + await hash(ip);
  const now = Date.now();
  const existing = await env.CONTACT_RATE_LIMIT.get(key);
  const recent = (existing ? JSON.parse(existing) : []).filter((time) => Number.isFinite(time) && now - time < WINDOW_SECONDS * 1000);
  if (recent.length >= MAX_PER_WINDOW) return false;
  recent.push(now);
  await env.CONTACT_RATE_LIMIT.put(key, JSON.stringify(recent), { expirationTtl: WINDOW_SECONDS });
  return true;
}

export async function onRequestPost({ request, env }) {
  if (!originAllowed(request, env)) return json({ message: "Origine de la demande non autorisée." }, 403);
  const contentType = request.headers.get("Content-Type") || "";
  if (!contentType.toLowerCase().includes("application/json")) return json({ message: "Format de demande invalide." }, 415);
  const declaredLength = Number(request.headers.get("Content-Length") || 0);
  if (declaredLength > MAX_REQUEST_BYTES) return json({ message: "Message trop volumineux." }, 413);

  let payload;
  try {
    const raw = await request.text();
    if (new TextEncoder().encode(raw).byteLength > MAX_REQUEST_BYTES) return json({ message: "Message trop volumineux." }, 413);
    payload = JSON.parse(raw);
  } catch {
    return json({ message: "Le contenu de la demande est invalide." }, 400);
  }

  if (!payload || typeof payload !== "object" || Array.isArray(payload)) {
    return json({ message: "Le contenu de la demande est invalide." }, 400);
  }

  // Honeypot: reject automated submissions without revealing the trap.
  if (clean(payload.website, 200)) return json({ message: "Demande refusée." }, 400);
  const startedAt = Number(payload.startedAt);
  const elapsed = Date.now() - startedAt;
  if (!Number.isFinite(startedAt) || elapsed < 2500 || elapsed > 24 * 60 * 60 * 1000) {
    return json({ message: "Veuillez vérifier le formulaire puis réessayer." }, 400);
  }

  if (typeof payload.email !== "string" || typeof payload.reason !== "string" || typeof payload.message !== "string" || (payload.name != null && typeof payload.name !== "string")) {
    return json({ message: "Certains champs sont manquants ou invalides." }, 400);
  }
  const name = clean(payload.name, 100);
  const email = clean(payload.email, 254);
  const reason = clean(payload.reason, 30);
  const message = clean(payload.message, 5000);
  if (!validEmail(email) || !ALLOWED_REASONS.has(reason) || message.length < 10 || String(payload.message || "").length > 5000) {
    return json({ message: "Certains champs sont manquants ou invalides." }, 400);
  }

  // Sending stays disabled until the owner configures the mail provider and KV binding.
  const { CONTACT_TO, CONTACT_FROM, RESEND_API_KEY, CONTACT_RATE_LIMIT } = env;
  if (!CONTACT_TO || !CONTACT_FROM || !RESEND_API_KEY || !CONTACT_RATE_LIMIT) {
    return json({ message: "Le service de contact n’est pas encore configuré. Merci de réessayer ultérieurement." }, 503);
  }

  try {
    if (!(await checkRateLimit(request, env))) {
      return json({ message: "Trop de demandes ont été envoyées. Veuillez réessayer plus tard." }, 429);
    }
  } catch {
    return json({ message: "Le service de protection anti-spam est momentanément indisponible." }, 503);
  }

  const reasonLabels = {
    suggestion: "Suggestion",
    error: "Signalement d’erreur",
    complaint: "Réclamation",
    copyright: "Droits d’auteur",
    other: "Autre demande"
  };
  const text = [
    "Nouvelle demande reçue via le formulaire KITN",
    "",
    "Motif : " + reasonLabels[reason],
    "Nom : " + (name || "Non renseigné"),
    "E-mail : " + email,
    "",
    "Message :",
    message,
    "",
    "Envoyé depuis le formulaire public KITN."
  ].join("\n");

  let mailResponse;
  try {
    mailResponse = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        "Authorization": "Bearer " + RESEND_API_KEY,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        from: CONTACT_FROM,
        to: [CONTACT_TO],
        reply_to: email,
        subject: "[KITN] " + reasonLabels[reason],
        text
      })
    });
  } catch {
    return json({ message: "L’envoi du message a échoué. Veuillez réessayer ultérieurement." }, 502);
  }

  if (!mailResponse.ok) {
    return json({ message: "Le service e-mail n’a pas pu accepter votre demande. Veuillez réessayer ultérieurement." }, 502);
  }
  return json({ ok: true }, 200);
}
