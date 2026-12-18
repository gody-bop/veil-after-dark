#!/usr/bin/env python3
"""VEIL After Dark — live MVP skeleton server (stdlib only, $0, local only).

Run: python3 app.py  ->  http://127.0.0.1:8787
No deployment, no external calls, no explicit generation. See PLAN.md gates
before any public launch."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import characters
import providers
import safety
import store
import replies
import town

ROOT = Path(__file__).parent
STATIC = ROOT / "static"
PORT = int(os.environ.get("VEIL_PORT", "8787"))

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    # -- helpers ---------------------------------------------------------
    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            return json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return {}

    def _file(self, path, ctype):
        p = STATIC / path
        if not p.exists():
            return self._json(404, {"error": "not_found"})
        body = p.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    # -- routes ----------------------------------------------------------
    def do_GET(self):
        self.path = self.path.split("?", 1)[0]  # allow ?v= cache-busting
        if self.path in ("/", "/index.html"):
            return self._file("index.html", "text/html; charset=utf-8")
        if self.path == "/styles.css":
            return self._file("styles.css", "text/css")
        if self.path == "/app.js":
            return self._file("app.js", "text/javascript")
        if self.path == "/health":
            return self._json(200, {"status": "ok", "mode": "skeleton"})
        if self.path == "/api/characters":
            return self._json(200, {"characters": characters.CHARACTERS})
        return self._json(404, {"error": "not_found"})

    def do_POST(self):
        data = self._body()

        if self.path == "/api/session":
            # Age gate: client must affirm 18+. Production replaces this with
            # providers.verify_age() + geo rules before any erotic content.
            if data.get("age_confirmed") is not True:
                return self._json(403, {"error": "age_gate",
                                        "detail": "VEIL is strictly 18+."})
            sid = store.new_session()
            return self._json(200, {"session_id": sid, "coins": store.FREE_COINS,
                                    "chat_cost": store.CHAT_COST})

        sid = data.get("session_id")
        session = store.get(sid) if sid else None
        if not session:
            return self._json(401, {"error": "no_session",
                                    "detail": "Pass the age gate first."})

        if self.path == "/api/chat":
            char = characters.get_character(data.get("character_id", ""))
            if not char:
                return self._json(400, {"error": "unknown_character"})
            allowed, reason = safety.check_prompt(data.get("message", ""))
            if not allowed:
                return self._json(400, {"error": "blocked", "reason": reason,
                                        "detail": "That request isn't allowed on VEIL. "
                                                  "Fictional adults only."})
            ok, coins = store.spend_chat(sid)
            if not ok:
                return self._json(402, {"error": "out_of_coins", "coins": coins,
                                        "detail": "Watch 4 ads for +30 coins and keep chatting free."})
            reply = providers.chat_reply(char, [], data["message"])
            if reply is None:
                reply = replies.reply(char, data["message"], store.memory(sid, char["id"]))
            return self._json(200, {"reply": reply, "coins": coins,
                                    "character": char["name"], "ai_label": True})

        # -- VEIL Town mini game ---------------------------------------
        if self.path == "/api/town":
            snap = store.town_snapshot(sid)
            by_id = {c["id"]: c for c in characters.CHARACTERS}
            return self._json(200, {
                "choice_cost": town.CHOICE_COST, **store.state(sid),
                "choices_made": snap["choices_made"],
                "locations": [town.public_location(snap, loc, by_id)
                              for loc in town.LOCATIONS]})

        if self.path == "/api/town/visit":
            loc = town.get_location(data.get("location_id", ""))
            if not loc:
                return self._json(400, {"error": "unknown_location"})
            event, repeat = store.town_visit(sid, loc)
            snap = store.town_snapshot(sid)
            by_id = {c["id"]: c for c in characters.CHARACTERS}
            return self._json(200, {
                "location": town.public_location(snap, loc, by_id),
                "event": {"id": event["id"], "title": event["title"],
                          "scene": event["scene"], "repeat": repeat,
                          "choices": [{"id": c[0], "label": c[1]}
                                      for c in event["choices"]]},
                "choice_cost": town.CHOICE_COST, **store.state(sid)})

        if self.path == "/api/town/choose":
            loc = town.get_location(data.get("location_id", ""))
            if not loc:
                return self._json(400, {"error": "unknown_location"})
            event = next((e for e in loc["events"]
                          if e["id"] == data.get("event_id")), None)
            if not event:
                return self._json(400, {"error": "unknown_event"})
            result, coins, err = store.town_choose(
                sid, loc, event, data.get("choice_id", ""))
            if err == "out_of_coins":
                return self._json(402, {"error": err, "coins": coins,
                    "detail": "Watch 4 ads for +30 coins to keep exploring VEIL Town."})
            if err:
                return self._json(400, {"error": err, "coins": coins})
            by_id = {c["id"]: c for c in characters.CHARACTERS}
            for r in result["characters"]:
                r["name"] = by_id[r["character_id"]]["name"]
            return self._json(200, {**result, "coins": coins,
                                    "choice_cost": town.CHOICE_COST})

        if self.path == "/api/town/private-scene":
            # Tasteful fade placeholder unlock. Richer scenes are a future
            # provider integration (providers.private_scene, fails closed)
            # behind written approval + real age verification + moderation.
            loc = town.get_location(data.get("location_id", ""))
            if not loc:
                return self._json(400, {"error": "unknown_location"})
            char = characters.get_character(data.get("character_id", ""))
            if not char:
                return self._json(400, {"error": "unknown_character"})
            info, coins, err = store.town_private_scene(sid, loc, char["id"])
            if err == "private_scene_locked":
                return self._json(403, {"error": err, "coins": coins, **info,
                    "detail": f"Raise affection with {char['name']} to "
                              f"{town.PRIVATE_SCENE_AFFECTION} (Close) to "
                              "unlock their private scene."})
            if err == "out_of_coins":
                return self._json(402, {"error": err, "coins": coins, **info,
                    "detail": "Watch 4 ads for +30 coins to unlock this "
                              "private scene."})
            if err:
                return self._json(400, {"error": err, "coins": coins})
            return self._json(200, {
                "scene": town.private_scene_fade(loc, char),
                "provider": providers.private_scene(char, {"location": loc["id"]}),
                "coins": coins, **info})

        if self.path == "/api/state":
            return self._json(200, store.state(sid))

        if self.path == "/api/rewarded-ad/start":
            if os.environ.get("VEIL_ENV") == "production":
                return self._json(501, providers.verify_ad_reward(data))
            token, secs, err = store.start_ad(sid)
            if err: return self._json(429, {"error": err, **store.state(sid)})
            return self._json(200, {"ad_token": token, "min_seconds": secs,
                                    "simulated": True, **store.state(sid)})

        if self.path == "/api/rewarded-ad/complete":
            # DEV PLACEHOLDER ONLY. Production: grant solely via ad-network
            # server callback verified in providers.verify_ad_reward().
            if os.environ.get("VEIL_ENV") == "production":
                return self._json(501, providers.verify_ad_reward(data))
            coins, in_bundle, granted, err = store.record_ad(sid, data.get("ad_token"))
            if err: return self._json(400, {"error": err, **store.state(sid)})
            return self._json(200, {"bundle_granted": granted, "simulated": True,
                                    **store.state(sid)})

        if self.path == "/api/image":
            return self._json(501, providers.generate_image(None, data.get("prompt", "")))

        if self.path == "/api/checkout":
            return self._json(501, providers.create_checkout(data.get("plan", "")))

        return self._json(404, {"error": "not_found"})

if __name__ == "__main__":
    print(f"VEIL skeleton on http://127.0.0.1:{PORT} (local only, not deployed)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
