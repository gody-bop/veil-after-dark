"""VEIL Town — original mini game (tasteful, non-explicit).

Explore locations, meet the fictional adult AI characters, make choices,
raise affection. Each choice costs coins; coins refill via the rewarded-ads
bundle (4 ads = +30) in store.py. All story text is original to VEIL.
"""

CHOICE_COST = 5  # coins per choice (half a chat)

# Private scene unlock (placeholder): at Close affection a character's
# private scene can be unlocked once for one ad-bundle worth of coins.
# The scene itself is a tasteful fade-to-black + morning-after card.
# Any richer version is a future provider integration (see
# providers.private_scene) gated on written adult-provider approval,
# real age verification and moderation — never generated in this skeleton.
PRIVATE_SCENE_AFFECTION = 50  # "Close" level
PRIVATE_SCENE_COST = 30       # coins, one-time per character (= 4-ad bundle)

LEVELS = [(75, "Devoted"), (50, "Close"), (25, "Flirting"),
          (10, "Acquainted"), (0, "Stranger")]


def level_for(affection):
    for threshold, name in LEVELS:
        if affection >= threshold:
            return name
    return "Stranger"


def hearts(affection):
    """0-5 hearts for UI."""
    return min(5, affection // 20 + (1 if affection > 0 else 0))


# Each location: host character(s), flavour, and rotating events.
# Event choice: (id, label, affection_delta, response)
LOCATIONS = [
    {"id": "gallery", "name": "Neon Gallery", "icon": "🎨",
     "desc": "After-hours art, low lights, one painting nobody can explain.",
     "characters": ["valentina"],
     "events": [
        {"id": "gallery-1", "title": "The Unlabelled Painting",
         "scene": "Valentina locks the gallery door and stops beside a canvas "
                  "with no title card. \"Everyone guesses wrong. Your turn.\"",
         "choices": [
            ("honest", "Admit you don't know, ask what she sees", 4,
             "\"Honesty. Rare.\" She steps closer and tells you the story "
             "behind the brushstrokes, watching your face, not the painting."),
            ("guess", "Invent a bold, romantic title for it", 3,
             "She laughs, surprised. \"Wrong — but I'd hang your version in "
             "the window.\" She writes your title on a card and pins it up."),
            ("phone", "Check your phone", -1,
             "\"The paintings are more patient than I am.\" She drifts to "
             "the next room, heels echoing."),
         ]},
        {"id": "gallery-2", "title": "Closing Time Toast",
         "scene": "Two glasses, the city glowing through tall windows. "
                  "\"To the people who stay late,\" Valentina says.",
         "choices": [
            ("toast", "Toast to her, not the art", 4,
             "\"Careful,\" she murmurs, smiling into her glass. \"Flattery "
             "works on me when it's specific.\""),
            ("ask", "Ask what success cost her", 3,
             "She goes quiet, then honest. By the second glass you know "
             "things her collectors never will."),
            ("rush", "Down the drink and check the time", 0,
             "\"In a hurry to be somewhere less interesting?\" She refills "
             "her own glass only."),
         ]},
     ]},
    {"id": "velvet-bar", "name": "The Velvet Bar", "icon": "🍸",
     "desc": "Zara runs the bar, the playlist, and everyone's secrets.",
     "characters": ["zara"],
     "events": [
        {"id": "bar-1", "title": "Your Usual?",
         "scene": "Zara slides a coaster toward you. \"I can read people in "
                  "one order. Prove me wrong.\"",
         "choices": [
            ("surprise", "\"Surprise me — dealer's choice\"", 4,
             "She grins and builds something smoky and sweet. \"Trust looks "
             "good on you. First one's on me.\""),
            ("classic", "Order a classic, perfectly made", 3,
             "\"Old soul.\" She makes it flawlessly and leans on the bar to "
             "watch your first sip."),
            ("water", "Just water, thanks", 1,
             "\"Hydrated and mysterious.\" She adds a twist of orange "
             "anyway, free of charge."),
         ]},
        {"id": "bar-2", "title": "Last Song",
         "scene": "Closing time. Zara kills the playlist and puts on one "
                  "slow song. \"House rules: nobody leaves mid-chorus.\"",
         "choices": [
            ("dance", "Offer your hand for a slow dance", 5,
             "She pretends to consider it, then takes your hand. The bar "
             "is empty, the song is long, neither of you minds."),
            ("sing", "Sing along, badly but bravely", 3,
             "She cracks up, then harmonises. \"Encore next Friday. "
             "That's an order.\""),
            ("leave", "Slip out before the chorus", -1,
             "\"Suit yourself,\" she calls, turning the music up for an "
             "audience of empty chairs."),
         ]},
     ]},
    {"id": "bookshop", "name": "Moonlit Bookshop", "icon": "📚",
     "desc": "Sofia writes in the back room; the shop cat judges everyone.",
     "characters": ["sofia"],
     "events": [
        {"id": "book-1", "title": "Stuck Chapter",
         "scene": "Sofia stares at a blank page. \"My heroine needs a reason "
                  "to stay in town. Give me one line.\"",
         "choices": [
            ("line", "\"She stayed because someone finally listened.\"", 5,
             "Sofia writes it down, then looks at you a moment too long. "
             "\"That's... going in the book. And maybe not just the book.\""),
            ("plot", "Suggest a dramatic plot twist", 3,
             "\"Chaos. I love it.\" She scribbles furiously, then reads it "
             "back in her best narrator voice."),
            ("shrug", "Shrug — you're no writer", 0,
             "\"Everyone's a writer at 1am,\" she says, turning back to "
             "the page."),
         ]},
        {"id": "book-2", "title": "Rainy Window Seat",
         "scene": "Rain hammers the glass. Sofia makes tea and claims the "
                  "window seat is \"strictly for two, house rules.\"",
         "choices": [
            ("sit", "Take the seat and the tea", 4,
             "Shoulders almost touching, she reads you her favourite "
             "passage. The rain does the rest."),
            ("recommend", "Ask for a book that changed her", 3,
             "She pulls a worn copy from behind the counter. \"Mine. "
             "Return it with your thoughts in the margins.\""),
            ("weather", "Complain about the rain", 0,
             "\"The rain is the best part,\" she says, hugging her mug."),
         ]},
     ]},
    {"id": "dance-studio", "name": "Rhythm Dance Studio", "icon": "💃",
     "desc": "Maya's mirror-walled studio, music always one beat ahead.",
     "characters": ["maya"],
     "events": [
        {"id": "dance-1", "title": "Two Left Feet",
         "scene": "Maya counts you in: \"Five, six, seven — relax! Dancing "
                  "is just walking with confidence.\"",
         "choices": [
            ("try", "Try the steps, laugh at your mistakes", 4,
             "\"There it is!\" She spins you, both of you laughing. "
             "\"Confidence unlocked. Same time tomorrow?\""),
            ("watch", "Ask her to show you first, slowly", 3,
             "She demonstrates, counts softly, then takes your hands to "
             "guide the rhythm."),
            ("refuse", "\"I don't dance.\"", -1,
             "\"Everyone dances. Some just need the right song — or the "
             "right partner.\" She turns the music down."),
         ]},
        {"id": "dance-2", "title": "Midnight Playlist",
         "scene": "Class is over. Maya queues her secret playlist. "
                  "\"One song. You pick the mood.\"",
         "choices": [
            ("slow", "\"Something slow\"", 4,
             "The lights dim to the studio's evening setting. She teaches "
             "you a slow turn, hand steady at your back."),
            ("fast", "\"Something that makes us sweat\"", 3,
             "She whoops and cranks it. Ten minutes later you're both "
             "breathless and grinning."),
            ("leave", "Head home early", 0,
             "\"Your loss,\" she calls, dancing anyway."),
         ]},
     ]},
    {"id": "jazz-kitchen", "name": "Dante's Jazz Kitchen", "icon": "🍝",
     "desc": "Six seats, one chef, vinyl crackling. Bookings are a rumour.",
     "characters": ["dante", "elena"],
     "events": [
        {"id": "kitchen-1", "title": "Chef's Table",
         "scene": "Dante sets a plate down without a menu. \"No choices "
                  "tonight. Trust the chef.\" Elena, at the next seat, "
                  "raises an eyebrow at you.",
         "choices": [
            ("trust", "Eat first, ask questions later", 4,
             "\"Good instinct.\" Dante watches you taste it like it's a "
             "verdict. Elena nods approval: \"He likes you. Rare.\""),
            ("ask", "Ask what inspired the dish", 3,
             "He tells you about a coastal town, a grandmother, and a "
             "recipe he swore he'd never share. Then he shares it."),
            ("salt", "Reach for the salt before tasting", -1,
             "Dante removes the salt cellar without a word. Elena hides "
             "a smile behind her wine."),
         ]},
        {"id": "kitchen-2", "title": "Elena's Negotiation",
         "scene": "Elena slides her business card across the counter. "
                  "\"I don't give these out. Convince me it wasn't a mistake.\"",
         "choices": [
            ("real", "Tell her something real about your ambitions", 4,
             "\"Ambition with honesty.\" She turns the card over and "
             "writes a private number. \"Use it wisely.\""),
            ("joke", "Make her laugh instead", 3,
             "She laughs — genuinely, surprised at herself. \"Dangerous. "
             "Keep the card.\""),
            ("brag", "List your achievements", 0,
             "\"A résumé,\" she says coolly, \"is not a personality.\""),
         ]},
     ]},
    {"id": "chess-club", "name": "The Chess Club", "icon": "♟️",
     "desc": "Ava's club. Losers make tea. Nobody has made Ava make tea.",
     "characters": ["ava", "roman"],
     "events": [
        {"id": "chess-1", "title": "Your Move",
         "scene": "Ava sets up the board, black pieces toward you. "
                  "\"I reward honesty and punish boring openings.\"",
         "choices": [
            ("bold", "Open boldly and accept the consequences", 4,
             "\"Interesting.\" For the first time all evening, Ava leans "
             "forward. The game — and the conversation — heats up."),
            ("learn", "Admit you're learning; ask her to teach", 3,
             "\"Honesty. My favourite opening.\" She resets the board and "
             "teaches you her signature trap."),
            ("phone", "Sneak a look at a chess app", -2,
             "\"I saw that.\" She closes the board. \"Come back when "
             "you're brave enough to lose properly.\""),
         ]},
        {"id": "chess-2", "title": "Roman's Blueprint",
         "scene": "Roman unrolls drawings for a rooftop garden above the "
                  "club. \"Every building needs one secret place.\"",
         "choices": [
            ("idea", "Suggest a hidden reading nook", 4,
             "He sketches it in immediately, initials it with both your "
             "names. \"Now it's ours. Don't tell Ava.\""),
            ("ask", "Ask about his favourite building", 3,
             "He talks until the club lights dim — steady, warm, "
             "completely absorbed. You could listen for hours."),
            ("yawn", "Yawn at the blueprints", 0,
             "\"Architecture isn't for everyone,\" he says, rolling the "
             "drawings away."),
         ]},
     ]},
    {"id": "beach", "name": "Sunset Beach", "icon": "🌅",
     "desc": "Kai's surf shack, Nina's climbing cove, golden hour daily.",
     "characters": ["kai", "nina"],
     "events": [
        {"id": "beach-1", "title": "First Wave",
         "scene": "Kai hands you a board. \"The ocean doesn't care about "
                  "your ego. That's why it's good for you.\"",
         "choices": [
            ("paddle", "Paddle out and wipe out with style", 4,
             "You surface laughing. Kai applauds from his board. "
             "\"Style points: maximum. Again?\""),
            ("watch", "Watch the sunset from the shack instead", 3,
             "\"Also valid.\" He sits beside you, two cold drinks, "
             "no rush at all."),
            ("complain", "Complain the water's cold", 0,
             "\"It's the ocean,\" Kai says gently. \"Cold is its thing.\""),
         ]},
        {"id": "beach-2", "title": "Nina's Cove",
         "scene": "Nina points up the cliff path. \"Sunrise spot. Twenty "
                  "minutes up. Worth every step — trust me?\"",
         "choices": [
            ("climb", "Climb with her, breathless and happy", 5,
             "At the top she shares her water and the whole horizon. "
             "\"See? Brave looks good on you.\""),
            ("halfway", "Go halfway and enjoy the view there", 3,
             "\"Halfway is still higher than yesterday.\" She sits with "
             "you, legs swinging over the cove."),
            ("no", "\"Heights aren't my thing.\"", 0,
             "\"Fair.\" She heads up alone, waving once from the path."),
         ]},
     ]},
    {"id": "music-room", "name": "Leo's Music Room", "icon": "🎸",
     "desc": "Marcus trains next door; Leo writes songs about everyone.",
     "characters": ["leo", "marcus"],
     "events": [
        {"id": "music-1", "title": "One Good Line",
         "scene": "Leo strums a chord. \"Give me one honest line and I'll "
                  "turn it into a chorus. No pressure.\"",
         "choices": [
            ("line", "Give him a true line about your life", 5,
             "He goes quiet, then plays it back as a melody. "
             "\"That's the song. That's the whole song.\""),
            ("joke", "Give him a ridiculous line", 3,
             "He performs it like a stadium anthem. You're both in "
             "tears laughing by the second verse."),
            ("pass", "Pass — too shy", 1,
             "\"Shy is a lyric too,\" he says, playing something soft."),
         ]},
        {"id": "music-2", "title": "Marcus's Challenge",
         "scene": "Marcus folds his arms. \"Ten push-ups or ten honest "
                  "answers. Your pick.\"",
         "choices": [
            ("pushups", "Drop and do the push-ups", 4,
             "\"Respect.\" He counts you in, then offers a hand up — "
             "and holds it a second longer than needed."),
            ("answers", "Choose the honest answers", 4,
             "By question six he's telling you his own truths back. "
             "\"Fair trade,\" he says. \"I like fair.\""),
            ("neither", "\"Neither, thanks\"", 0,
             "\"Then we just sit.\" He sits. The silence is... actually "
             "kind of nice."),
         ]},
     ]},
]

_BY_ID = {loc["id"]: loc for loc in LOCATIONS}


def get_location(location_id):
    return _BY_ID.get(location_id)


def new_town_state():
    return {"affection": {}, "visited": {}, "completed": [],
            "choices_made": 0, "current_location": None,
            "private_scenes_unlocked": []}  # character ids, one-time unlock


def private_scene_status(state, location):
    """Per-host private-scene eligibility/unlock state for the UI."""
    unlocked = set(state.get("private_scenes_unlocked", []))
    return {
        "cost": PRIVATE_SCENE_COST,
        "required_affection": PRIVATE_SCENE_AFFECTION,
        "required_level": level_for(PRIVATE_SCENE_AFFECTION),
        "placeholder": True,
        "explicit": False,
        "hosts": [{
            "character_id": cid,
            "affection": state["affection"].get(cid, 0),
            "eligible": state["affection"].get(cid, 0) >= PRIVATE_SCENE_AFFECTION,
            "unlocked": cid in unlocked,
        } for cid in location["characters"]],
    }


def private_scene_fade(location, character):
    """Tasteful fade-to-black placeholder scene. Non-explicit by design:
    the door closes, the screen fades, morning arrives. This is the whole
    scene until/unless an approved provider is wired (providers.py)."""
    name = character["name"]
    return {
        "title": f"Private moment with {name}",
        "location": location["name"],
        "character_id": character["id"],
        "character": name,
        "ai_label": True,
        "placeholder": True,
        "explicit": False,
        "fade": (f"{name} takes your hand and leads you away from the noise "
                 f"of {location['name']}, somewhere quieter, just the two "
                 "of you. The lights lower. The door closes softly. "
                 "…fade to black."),
        "morning_after": (f"Morning. {name} is already awake, coffee in "
                          "hand, smiling like the two of you share a secret "
                          "the whole town would envy. \"Same time tonight?\""),
        "note": ("Placeholder fade scene. A richer private scene launches "
                 "only with an approved adult provider, real age "
                 "verification and moderation in place."),
    }


def next_event(state, location):
    """First uncompleted event; after all done, rotate by visit count."""
    done = set(state["completed"])
    for event in location["events"]:
        if event["id"] not in done:
            return event, False
    idx = state["visited"].get(location["id"], 0) % len(location["events"])
    return location["events"][idx], True


def public_location(state, location, characters_by_id):
    hosts = []
    for cid in location["characters"]:
        c = characters_by_id[cid]
        aff = state["affection"].get(cid, 0)
        hosts.append({"id": cid, "name": c["name"], "type": c["type"],
                      "age": c["age"], "affection": aff,
                      "level": level_for(aff), "hearts": hearts(aff)})
    return {"id": location["id"], "name": location["name"],
            "icon": location["icon"], "desc": location["desc"],
            "hosts": hosts, "visits": state["visited"].get(location["id"], 0),
            "private_scene": private_scene_status(state, location)}


def apply_choice(state, location, event, choice_id):
    """Apply a choice to town state. Returns result dict or None if the
    choice doesn't belong to the event. Caller handles coin spending."""
    choice = next((c for c in event["choices"] if c[0] == choice_id), None)
    if choice is None:
        return None
    _, label, delta, response = choice
    repeat = event["id"] in state["completed"]
    if repeat and delta > 1:
        delta = 1  # diminishing returns on replays
    results = []
    for cid in location["characters"]:
        before = state["affection"].get(cid, 0)
        after = max(0, min(100, before + delta))
        state["affection"][cid] = after
        results.append({"character_id": cid, "affection": after,
                        "delta": after - before, "level": level_for(after),
                        "hearts": hearts(after),
                        "level_up": level_for(after) != level_for(before)
                        and after > before})
    if not repeat:
        state["completed"].append(event["id"])
    state["choices_made"] += 1
    return {"label": label, "response": response, "repeat": repeat,
            "characters": results}
