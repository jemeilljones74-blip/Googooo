import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const cors = {
  "Access-Control-Allow-Origin": Deno.env.get("APP_ORIGIN") ?? "https://localhost",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return Response.json({ error: "Method not allowed" }, { status: 405, headers: cors });

  const auth = req.headers.get("Authorization") ?? "";
  if (!auth.startsWith("Bearer ")) return Response.json({ error: "Authentication required" }, { status: 401, headers: cors });

  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const anonKey = Deno.env.get("SUPABASE_ANON_KEY");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const stripeKey = Deno.env.get("STRIPE_SECRET_KEY");
  const projectPrice = Deno.env.get("STRIPE_PROJECT_PRICE_ID");
  const studioPrice = Deno.env.get("STRIPE_STUDIO_PRICE_ID");
  const successUrl = Deno.env.get("STRIPE_SUCCESS_URL");
  const cancelUrl = Deno.env.get("STRIPE_CANCEL_URL");
  if (![supabaseUrl, anonKey, serviceKey, stripeKey, projectPrice, studioPrice, successUrl, cancelUrl].every(Boolean)) {
    return Response.json({ error: "Billing service is not configured" }, { status: 503, headers: cors });
  }

  try {
    const token = auth.slice(7);
    const userClient = createClient(supabaseUrl!, anonKey!, { global: { headers: { Authorization: auth } } });
    const { data: { user }, error: userError } = await userClient.auth.getUser(token);
    if (userError || !user) return Response.json({ error: "Invalid account session" }, { status: 401, headers: cors });

    const body = await req.json();
    const plan = body?.plan;
    if (plan !== "project" && plan !== "studio") return Response.json({ error: "Unknown plan" }, { status: 400, headers: cors });
    const price = plan === "project" ? projectPrice! : studioPrice!;

    const form = new URLSearchParams();
    form.set("mode", "subscription");
    form.set("line_items[0][price]", price);
    form.set("line_items[0][quantity]", "1");
    form.set("client_reference_id", user.id);
    form.set("metadata[supabase_user_id]", user.id);
    form.set("subscription_data[metadata][supabase_user_id]", user.id);
    form.set("success_url", successUrl!);
    form.set("cancel_url", cancelUrl!);

    const response = await fetch("https://api.stripe.com/v1/checkout/sessions", {
      method: "POST",
      headers: { Authorization: `Bearer ${stripeKey}`, "Content-Type": "application/x-www-form-urlencoded" },
      body: form,
    });
    const result = await response.json();
    if (!response.ok || typeof result.url !== "string") {
      return Response.json({ error: "Checkout session could not be created" }, { status: 502, headers: cors });
    }
    return Response.json({ checkout_url: result.url }, { headers: { ...cors, "Cache-Control": "no-store" } });
  } catch {
    return Response.json({ error: "Invalid checkout request" }, { status: 400, headers: cors });
  }
});
