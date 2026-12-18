"""In-memory session/coin store. Production: DB + server-side ad callbacks."""
import secrets, threading, time
import town
FREE_COINS=70; CHAT_COST=10; AD_BUNDLE_COUNT=4; AD_BUNDLE_COINS=30
MAX_BUNDLES_PER_SESSION=10   # cost guardrail: ads must cover model cost
AD_MIN_SECONDS=3             # simulated ad minimum watch (dev)
_lock=threading.Lock(); _sessions={}

def new_session():
    sid=secrets.token_urlsafe(24)
    with _lock:
        _sessions[sid]={"coins":FREE_COINS,"ads_watched_in_bundle":0,"chats":0,
          "total_ads":0,"bundles":0,"memory":{},"ad_token":None,"ad_started":0,
          "town":town.new_town_state()}
    return sid

def get(sid):
    with _lock:
        s=_sessions.get(sid); return dict(s) if s else None

def state(sid):
    s=get(sid)
    if not s: return None
    return {"coins":s["coins"],"chats":s["chats"],"ads_in_bundle":s["ads_watched_in_bundle"],
      "bundle_needed":AD_BUNDLE_COUNT,"bundle_coins":AD_BUNDLE_COINS,
      "total_ads":s["total_ads"],"bundles":s["bundles"],
      "bundles_left":max(0,MAX_BUNDLES_PER_SESSION-s["bundles"])}

def spend_chat(sid):
    with _lock:
        s=_sessions.get(sid)
        if not s or s["coins"]<CHAT_COST: return False,(s["coins"] if s else 0)
        s["coins"]-=CHAT_COST; s["chats"]+=1; return True,s["coins"]

def memory(sid,character_id):
    with _lock:
        s=_sessions[sid]; return s["memory"].setdefault(character_id,{"turn":0})

def start_ad(sid):
    """Issue one-time ad token. Returns (token,min_seconds,error)."""
    with _lock:
        s=_sessions.get(sid)
        if not s: return None,0,"no_session"
        if s["bundles"]>=MAX_BUNDLES_PER_SESSION: return None,0,"daily_cap"
        s["ad_token"]=secrets.token_urlsafe(16); s["ad_started"]=time.time()
        return s["ad_token"],AD_MIN_SECONDS,None

def record_ad(sid,token=None,force=False):
    """Complete an ad. Token + min watch enforced unless force (tests/legacy).
    Returns (coins,ads_in_bundle,granted,error)."""
    with _lock:
        s=_sessions.get(sid)
        if not s: return 0,0,False,"no_session"
        if not force:
            if not token or token!=s["ad_token"]: return s["coins"],s["ads_watched_in_bundle"],False,"bad_token"
            if time.time()-s["ad_started"]<AD_MIN_SECONDS: return s["coins"],s["ads_watched_in_bundle"],False,"too_fast"
        s["ad_token"]=None; s["ads_watched_in_bundle"]+=1; s["total_ads"]+=1
        granted=False
        if s["ads_watched_in_bundle"]>=AD_BUNDLE_COUNT:
            s["coins"]+=AD_BUNDLE_COINS; s["ads_watched_in_bundle"]=0; s["bundles"]+=1; granted=True
        return s["coins"],s["ads_watched_in_bundle"],granted,None

def town_snapshot(sid):
    """Copy of town state (for rendering locations), or None."""
    import copy
    with _lock:
        s=_sessions.get(sid)
        return copy.deepcopy(s["town"]) if s else None

def town_visit(sid, location):
    """Record a visit; return (event, is_repeat)."""
    with _lock:
        s=_sessions[sid]; t=s["town"]
        t["visited"][location["id"]]=t["visited"].get(location["id"],0)+1
        t["current_location"]=location["id"]
        return town.next_event(t, location)

def town_choose(sid, location, event, choice_id):
    """Validate + spend coins + apply choice atomically.
    Returns (result_or_None, coins, error_or_None)."""
    with _lock:
        s=_sessions.get(sid)
        if not s: return None,0,"no_session"
        if not any(c[0]==choice_id for c in event["choices"]):
            return None,s["coins"],"unknown_choice"
        if s["coins"]<town.CHOICE_COST:
            return None,s["coins"],"out_of_coins"
        s["coins"]-=town.CHOICE_COST
        result=town.apply_choice(s["town"], location, event, choice_id)
        return result,s["coins"],None

def town_private_scene(sid, location, character_id):
    """Unlock (once, PRIVATE_SCENE_COST coins) or replay a character's
    private-scene fade placeholder. Atomic validate -> spend -> unlock.
    Returns (info_or_None, coins, error_or_None); errors spend nothing:
    no_session / not_host / private_scene_locked / out_of_coins."""
    with _lock:
        s=_sessions.get(sid)
        if not s: return None,0,"no_session"
        t=s["town"]
        if character_id not in location["characters"]:
            return None,s["coins"],"not_host"
        affection=t["affection"].get(character_id,0)
        unlocked=t.setdefault("private_scenes_unlocked",[])
        already=character_id in unlocked
        if not already:
            if affection<town.PRIVATE_SCENE_AFFECTION:
                return ({"affection":affection,
                         "required_affection":town.PRIVATE_SCENE_AFFECTION},
                        s["coins"],"private_scene_locked")
            if s["coins"]<town.PRIVATE_SCENE_COST:
                return ({"affection":affection,
                         "cost":town.PRIVATE_SCENE_COST},
                        s["coins"],"out_of_coins")
            s["coins"]-=town.PRIVATE_SCENE_COST
            unlocked.append(character_id)
        return ({"affection":affection,"already_unlocked":already,
                 "charged":0 if already else town.PRIVATE_SCENE_COST,
                 "cost":town.PRIVATE_SCENE_COST,
                 "required_affection":town.PRIVATE_SCENE_AFFECTION,
                 "unlocked":list(unlocked)}, s["coins"], None)
