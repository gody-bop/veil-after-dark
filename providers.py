"""Provider integration points. Every provider FAILS CLOSED when unconfigured:
no keys in code, env vars only (see config.example.env), no network calls in
the skeleton. Wire real providers here only after written ToS/approval checks
in PLAN.md. Never log secrets."""

import os

def _configured(*names):
    return all(os.environ.get(n) for n in names)

# --- LLM chat -------------------------------------------------------------
def chat_reply(character, history, user_message):
    """Return a reply string, or None if no LLM provider is configured.
    Production: call an adult-permitted LLM API with the character personality
    prompt + memory, enforce per-user daily caps, moderate output."""
    if not _configured("VEIL_LLM_API_KEY", "VEIL_LLM_MODEL"):
        return None  # caller falls back to canned non-explicit placeholder
    raise NotImplementedError("LLM provider not wired yet — see PLAN.md build order step 2")

# --- Image generation (premium, disabled) ---------------------------------
def generate_image(character, prompt):
    """Explicit generation is OUT of scope for this skeleton. Production:
    adult-permitted image API, premium-gated, fictional adults only,
    private storage with signed URLs."""
    return {"status": "not_configured",
            "detail": "Image studio launches with premium, after provider approval."}

# --- Private scenes (VEIL Town unlock, placeholder) ------------------------
def private_scene(character, context):
    """Integration point for a richer VEIL Town private scene.

    FAILS CLOSED. The skeleton only ever serves the tasteful fade-to-black
    placeholder from town.private_scene_fade(); this function generates
    nothing. Wire a real provider here ONLY after ALL of: written approval
    from an adult-permitted provider for this exact product, real age
    verification (not self-attestation), geo rules, output moderation,
    fictional-adults-only + consent checks, and adult-allowed hosting/legal
    pages (see PLAN.md). Even then, cap cost per unlock against ad revenue.
    """
    if not _configured("VEIL_PRIVATE_SCENE_PROVIDER",
                       "VEIL_PRIVATE_SCENE_API_KEY"):
        return {"status": "not_configured", "explicit": False,
                "placeholder": "fade",
                "detail": "Private scenes are a tasteful fade placeholder "
                          "until an adult provider approves VEIL in writing."}
    raise NotImplementedError(
        "Private-scene provider not wired yet — approval, age verification "
        "and moderation gates in PLAN.md come first")

# --- Age verification ------------------------------------------------------
def verify_age(token):
    """Production: verify a token from the age-verification provider
    server-side. Self-attestation in the UI is NOT legal verification."""
    if not _configured("VEIL_AGE_VERIFY_API_KEY"):
        return {"status": "not_configured", "verified": False}
    raise NotImplementedError("Age-verification provider not wired yet")

# --- Rewarded ads ----------------------------------------------------------
def verify_ad_reward(callback_payload):
    """Production: ONLY grant coins on a server-to-server callback from an
    adult-friendly ad network, verified with VEIL_ADS_CALLBACK_SECRET.
    Never trust a client-side 'ad watched' claim."""
    if not _configured("VEIL_ADS_NETWORK_ID", "VEIL_ADS_CALLBACK_SECRET"):
        return {"status": "not_configured", "granted": False}
    raise NotImplementedError("Ad network not wired yet")

# --- Payments (phase 2) ----------------------------------------------------
def create_checkout(plan):
    """Premium stays disabled until a processor (Verotel first) approves the
    exact product in writing. No annual fee before that approval."""
    return {"status": "not_configured",
            "detail": "Premium opens after processor written approval."}
