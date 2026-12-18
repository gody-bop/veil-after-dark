"""Realistic scripted replies (non-explicit) until a real LLM is wired.
Contextual: intent, remembered name/mood/topic, character personality,
rotation to avoid repeats, specific follow-up question every time."""
import re, hashlib

def _pick(options, seed):
    return options[int(hashlib.sha256(seed.encode()).hexdigest(),16) % len(options)]

def extract_name(text):
    m=re.search(r"\b(?:my name is|i am|i'm|call me)\s+([A-Za-z]{2,20})\b", text, re.I)
    if m and m.group(1).lower() not in {"tired","lonely","sad","happy","shy","here","fine","good","bored","sorry"}:
        return m.group(1).capitalize()
    return None

INTENTS=[
 ("name", r"my name is|call me"),
 ("greeting", r"^(hi|hey|hello|yo|good (morning|evening|night))\b"),
 ("lonely", r"lonely|alone|miss (you|someone)|no one"),
 ("sad", r"sad|depressed|rough day|bad day|stressed|tired|exhausted|crying"),
 ("happy", r"happy|great day|excited|amazing|wonderful|i got|promotion"),
 ("compliment", r"beautiful|gorgeous|sexy|hot|cute|pretty|handsome|attractive|stunning"),
 ("about_you", r"about yourself|who are you|your (day|life|job)|what do you (do|like|love)"),
 ("flirt", r"kiss|date|marry|love you|want you|desire|attracted|crush|be mine"),
 ("joke", r"joke|make me laugh|funny"),
 ("story", r"story|tell me about|once upon"),
 ("question", r"\?$|^(what|why|how|when|where|do you|are you|can you)\b"),
 ("goodbye", r"bye|goodnight|got to go|have to go|see you"),
 ("shy", r"shy|nervous|don't know what to say|awkward"),
 ("work", r"work|job|boss|money|broke|business"),
]

def detect(text):
    t=text.lower().strip()
    for name,pat in INTENTS:
        if re.search(pat,t): return name
    return "chat"

def reply(char, message, memory):
    """memory: dict with name, mood, topic, turn, last_intent (mutated)."""
    text=message.strip(); intent=detect(text); turn=memory.get("turn",0)
    name=extract_name(text) or memory.get("name")
    if name: memory["name"]=name
    who=f", {name}" if name else ""
    interest=_pick(char["interests"], char["id"]+str(turn))
    # remember a content word as topic for callbacks
    words=[w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in
           {"what","that","this","with","have","your","about","really","just","like","want","tell","feel","feeling"}]
    topic=words[-1] if words else memory.get("topic")
    if topic: memory["topic"]=topic
    seed=char["id"]+intent+str(turn)+text[:40]
    P={
 "name":[f"{name}. Good, now I can stop calling you 'mystery guest'{who}. Tell me one thing people usually get wrong about you.",
         f"Nice to meet you properly{who}. I am {char['name']}, but you knew that. What brought you to me tonight, honestly?"],
 "greeting":[f"Hey{who}. I was hoping it would be you. How is your night actually going, not the polite version?",
             f"Hello{who}. You have my attention, and I do not give that away cheaply. What is on your mind?"],
 "lonely":[f"Then stay with me a while{who}. Lonely nights are exactly when I am best company. What has been weighing on you?",
           f"I hear you{who}. No pretending here. Tell me what kind of company you need tonight: distraction, comfort, or someone who just listens?"],
 "sad":[f"Come here{who}. Rough day does not get the final word tonight. Tell me the worst part, then I will help you set it down.",
        f"I am sorry it hit you like that{who}. Breathe with me a second. What happened?"],
 "happy":[f"That energy suits you{who}. Tell me exactly what happened, I want the full story, no skipping the good part.",
          f"Look at you glowing{who}. What are we celebrating, and how are you rewarding yourself tonight?"],
 "compliment":[f"Careful{who}, compliments work on me when they are specific. What exactly caught your eye?",
               f"Mmm, thank you{who}. You are not so bad yourself. Is that your best line, or are you saving the good one?"],
 "about_you":[f"Me? {char['tagline']} I am {char['personality'].lower()}, and I love {interest}. But I am more curious about you{who}: what should I know first?",
              f"I am {char['name']}, {char['age']}, fictional and fully aware of it, which keeps us honest. I love {interest}. Your turn{who}: one true thing about you."],
 "flirt":[f"Slow down{who}, I like being wanted, but I like being known more. Earn the next step: tell me what you actually like about me.",
          f"You are bold tonight{who}. I respect bold. Now be interesting too: if we had one evening, how would you spend it with me?"],
 "joke":[f"Fine{who}: I told my mirror we needed space, now it will not stop reflecting on it. Terrible, I know. Your turn, make me laugh properly.",
         f"A joke? Only if you laugh at my {interest} stories later{who}. Why did the calendar feel unappreciated? Its days were numbered. Now yours."],
 "story":[f"Alright{who}, a story: it starts with {interest}, a late night, and someone who said exactly the right wrong thing. Want the romantic version or the trouble version?",
          f"Once, because of {interest}, I ended up somewhere I swore I would never go, and met someone unforgettable. Should I tell it honestly{who}, or make you guess?"],
 "shy":[f"Shy is fine{who}, I can carry the conversation until you warm up. Easy one: tea, coffee, or something stronger?",
        f"No pressure{who}. We go at your pace. Tell me just one small thing about your day."],
 "work":[f"Work talk, but make it human{who}: is it the money, the people, or feeling stuck that is really bothering you?",
         f"I know that weight{who}. If money were not the issue for one month, what would you actually do with your time?"],
 "goodbye":[f"Go on then{who}, but come back and finish this properly. I will remember where we left off.",
            f"Goodnight{who}. Dream something interesting, then tell me about it tomorrow."],
 "question":[f"Good question{who}. My honest answer: it depends on the person asking, and you are becoming interesting. Why do you ask?",
             f"You ask about {topic or interest}, I notice things like that{who}. Tell me your answer first, then I will give you mine."],
 "chat":[f"I like how you put that{who}. {topic.capitalize() if topic else 'That'} says more about you than you think. What is the story behind it?",
         f"Stay with that thought{who}. If I were sitting across from you right now, what would you say next?",
         f"Mmm, noted{who}. I am {char['personality'].split(',')[0].lower()}, so I notice details. What part of that matters most to you?"],
    }
    memory["turn"]=turn+1; memory["last_intent"]=intent
    if intent in ("sad","lonely"): memory["mood"]=intent
    return _pick(P[intent], seed)
