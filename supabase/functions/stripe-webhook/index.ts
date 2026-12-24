import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

function constantTimeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let result = 0;
  for (let i = 0; i < a.length; i++) result |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return result === 0;
}

async function hmacHex(secret: string, message: string): Promise<string> {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const signature = new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(message)));
  return [...signature].map((b) => b.toString(16).padStart(2, "0")).join("");
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });
  const secret = Deno.env.get("STRIPE_WEBHOOK_SECRET");
  const url = Deno.env.get("SUPABASE_URL");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const projectPrice = Deno.env.get("STRIPE_PROJECT_PRICE_ID");
  const studioPrice = Deno.env.get("STRIPE_STUDIO_PRICE_ID");
  if (![secret, url, serviceKey, projectPrice, studioPrice].every(Boolean)) return new Response("Webhook unavailable", { status: 503 });

  const raw = await req.text();
  if (!raw || raw.length > 1_000_000) return new Response("Invalid payload", { status: 413 });
  const header = req.headers.get("Stripe-Signature") ?? "";
  const fields = header.split(",").map((part) => part.trim().split("=", 2));
  const timestamps = fields.filter(([k]) => k === "t").map(([, v]) => v);
  const signatures = fields.filter(([k]) => k === "v1").map(([, v]) => v);
  if (timestamps.length !== 1 || signatures.length === 0 || !/^\d+$/.test(timestamps[0])) return new Response("Invalid signature header", { status: 400 });
  const timestamp = Number(timestamps[0]);
  if (Math.abs(Math.floor(Date.now() / 1000) - timestamp) > 300) return new Response("Expired signature", { status: 400 });
  const expected = await hmacHex(secret!, `${timestamp}.${raw}`);
  if (!signatures.some((candidate) => constantTimeEqual(expected, candidate))) return new Response("Signature verification failed", { status: 400 });

  let event: any;
  try { event = JSON.parse(raw); } catch { return new Response("Invalid JSON", { status: 400 }); }
  const allowed = new Set(["customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"]);
  if (!event?.id?.startsWith("evt_") || !allowed.has(event.type) || !event.data?.object) return new Response("Unsupported event", { status: 400 });

  const subscription = event.data.object;
  const priceId = subscription.items?.data?.[0]?.price?.id;
  const plan = priceId === projectPrice ? "project" : priceId === studioPrice ? "studio" : null;
  if (!plan) return new Response("Unrecognized price", { status: 400 });

  const admin = createClient(url!, serviceKey!);
  const { data, error } = await admin.rpc("apply_lumen_stripe_subscription_event", {
    p_event_id: event.id,
    p_event_type: event.type,
    p_event: event,
    p_plan: plan,
  });
  if (error) return new Response("Subscription event could not be applied", { status: 500 });
  return Response.json({ received: true, applied: data === true });
});
