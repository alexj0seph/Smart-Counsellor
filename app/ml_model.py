import random

# ==================================================
# COMPREHENSIVE COUNSELLING CHATBOT
# ==================================================

# Session memory
session_data = {
    "user_name": None,
    "mood_history": [],
    "topics_discussed": [],
    "last_mood": None
}

# ==================================================
# CRISIS & SAFETY
# ==================================================
CRISIS_PATTERNS = [
    r"\b(suicide|suicidal|kill myself|end my life|better dead|want to die|harm myself|hurt myself)\b",
    r"\b(overdose|cut myself|jump|hanging|poison|pills)\b",
]

SEVERE_DISTRESS_PATTERNS = [
    r"\b(hopeless|worthless|empty|numb|can'?t go on|no reason to live|everyone better off)\b",
]

# ==================================================
# MOOD CATEGORIES & RESPONSES
# ==================================================
MOOD_RESPONSES = {
    "anxiety": {
        "acknowledgment": [
            "I hear you. Anxiety can feel so overwhelming and frightening.",
            "Thank you for telling me. Anxiety is so hard to deal with.",
            "That sounds really distressing. I want to help you through this."
        ],
        "exploration": [
            "Can you tell me what has been making you feel most anxious?",
            "When did you first notice these feelings starting?",
            "What do you think might be contributing to how you're feeling?"
        ],
        "coping": [
            "Have you found anything that helps calm you down when anxiety hits?",
            "Taking slow, deep breaths can sometimes help. Have you tried that?",
            "Grounding yourself by naming 5 things you can see, 4 you can touch - does that help?"
        ]
    },
    "depression": {
        "acknowledgment": [
            "I'm so sorry you're feeling this way. Depression is so heavy to carry.",
            "Thank you for opening up. What you're feeling matters.",
            "I hear you. Depression can make everything feel so exhausting."
        ],
        "exploration": [
            "How long have you been feeling this way?",
            "What has been the hardest part of your day?",
            "Have you experienced times when you felt a bit better?"
        ],
        "support": [
            "Are you able to talk to someone you trust about how you're feeling?",
            "Sometimes small things can help - have you been able to get outside or rest?",
            "Remember: this feeling is temporary, even though it doesn't feel that way right now."
        ]
    },
    "sadness": {
        "acknowledgment": [
            "I'm here with you. It's okay to feel sad.",
            "Thank you for sharing this. Your feelings are valid.",
            "I'm sorry you're hurting. Being sad is a real and important emotion."
        ],
        "exploration": [
            "Would you like to tell me what brought these feelings on?",
            "What has been weighing on you lately?",
            "Is there something specific that's been making you feel this way?"
        ],
        "validation": [
            "It's completely okay to feel sad. You don't have to pretend.",
            "You don't have to be strong all the time. It's okay to let it out.",
            "Your pain is real and it matters."
        ]
    },
    "loneliness": {
        "acknowledgment": [
            "Loneliness can be one of the hardest feelings to bear.",
            "I'm here. Being lonely doesn't mean you're alone.",
            "Thank you for telling me. That takes courage."
        ],
        "exploration": [
            "When did you start feeling this way?",
            "Is there someone in your life you'd like to connect with but find it difficult?",
            "What does loneliness look like for you?"
        ],
        "encouragement": [
            "Connection can happen in small ways. Sometimes even a text to someone can help.",
            "You reached out to me today - that shows real strength.",
            "Being alone is different from being lonely. Both can be worked through."
        ]
    },
    "anger": {
        "acknowledgment": [
            "Anger is a natural emotion. It's okay to feel angry.",
            "I hear you. Something has clearly upset you.",
            "Thank you for trusting me with this."
        ],
        "exploration": [
            "What happened that made you feel this way?",
            "Who or what has been making you feel angry?",
            "Is this anger recent or have you been feeling it for a while?"
        ],
        "processing": [
            "Anger often masks other feelings. Do you think there might be something else beneath this?",
            "It's okay to feel angry. What matters is how we express it.",
            "Have you been able to express this anger in a healthy way?"
        ]
    },
    "fear": {
        "acknowledgment": [
            "Fear is one of the most basic human emotions. What you're feeling makes sense.",
            "I'm here. You don't have to face your fears alone.",
            "It takes courage to admit when we're scared."
        ],
        "exploration": [
            "What are you most afraid of right now?",
            "Is this fear related to something specific, or does it feel more general?",
            "When did you first start feeling afraid?"
        ],
        "reassurance": [
            "Fear feels overwhelming, but it passes. You are stronger than you know.",
            "One step at a time. You don't have to face everything at once.",
            "I'm here with you. You're not alone in this."
        ]
    },
    "stress": {
        "acknowledgment": [
            "Stress can feel like too much to handle. I'm here.",
            "Thank you for sharing. Life can get so overwhelming.",
            "I hear you. So much pressure can be exhausting."
        ],
        "exploration": [
            "What has been most stressful for you lately?",
            "Is there one thing that's been weighing on you the most?",
            "How long have you been feeling this stressed?"
        ],
        "self_care": [
            "Have you been taking breaks to rest and recharge?",
            "Sometimes listing what we can control and what we can't helps reduce stress.",
            "Be gentle with yourself. You're doing the best you can."
        ]
    },
    "relationship": {
        "acknowledgment": [
            "Relationships can be so complicated and emotional.",
            "I'm here to listen. Relationship struggles are real challenges.",
            "Thank you for trusting me with this."
        ],
        "exploration": [
            "Can you tell me more about what's happening?",
            "How has this been affecting you?",
            "What would you like to see happen in this relationship?"
        ],
        "insight": [
            "Sometimes stepping back helps us see things more clearly.",
            "Your feelings in this matter are valid.",
            "What does your gut tell you about this situation?"
        ]
    },
    "grief": {
        "acknowledgment": [
            "I'm so sorry for what you're going through. Grief is one of the hardest things.",
            "There are no words for loss, but I'm here with you.",
            "Losing someone hurts in ways words can't describe."
        ],
        "exploration": [
            "Would you like to tell me about who you lost?",
            "How are you coping with this loss?",
            "What has been the hardest part of this?"
        ],
        "support": [
            "Grief has no timeline. Take all the time you need.",
            "It's okay to feel all the emotions that come with loss.",
            "Being sad means you loved deeply. That love doesn't disappear."
        ]
    },
    "self_harm": {
        "acknowledgment": [
            "I hear you. When emotions feel too big, our bodies sometimes respond in certain ways.",
            "Thank you for telling me. This takes real courage.",
            "I'm here with you. You don't have to face this alone."
        ],
        "exploration": [
            "Can you tell me more about what you're going through?",
            "What has been happening that led to these feelings?",
            "Do you have support around you?"
        ],
        "resources": [
            "Your safety matters. If you're in immediate danger, please reach out to 988 (Suicide & Crisis Lifeline).",
            "There are people who want to help you through this.",
            "You deserve support and care."
        ]
    }
}

# ==================================================
# GENERAL RESPONSES
# ==================================================
GREETING_RESPONSES = [
    "Hello! I'm so glad you're here. Take your time - share whatever feels right.",
    "Hi there. Welcome. I'm here to listen without judgment.",
    "Hello! Thanks for reaching out. How are you feeling right now?",
    "Hey! I'm here for you. What's on your mind?",
    "Hi! It's good to see you. Tell me how you're doing."
]

THANK_YOU_RESPONSES = [
    "You're welcome. I'm here for you. Is there more you'd like to share?",
    "Of course. Thank you for trusting me. How are you feeling?",
    "You're welcome. I'm glad you feel comfortable here. What's on your heart?"
]

NOT_UNDERSTAND_RESPONSES = [
    "I want to make sure I understand. Can you tell me more?",
    "I'm listening. Take your time to explain what you mean.",
    "Help me understand better what you're going through."
]

DEFAULT_RESPONSES = [
    "I'm here to listen. Tell me more about what you're going through.",
    "What's been happening for you lately?",
    "How have you been feeling about all this?",
    "Take your time. I'm here to listen.",
    "What matters most to you in this situation?",
    "Can you tell me more about that?",
    "I'm here with you. What would be helpful to talk about?"
]

# ==================================================
# HELPER FUNCTIONS
# ==================================================
def detect_mood(text):
    text = text.lower()
    
    # Crisis first
    for pattern in CRISIS_PATTERNS:
        import re
        if re.search(pattern, text):
            return "crisis"
    
    for pattern in SEVERE_DISTRESS_PATTERNS:
        import re
        if re.search(pattern, text):
            return "severe_distress"
    
    # Mood detection
    mood_keywords = {
        "anxiety": ["anxious", "anxiety", "panic", "worried", "nervous", "fear", "scared", "overwhelmed", "racing thoughts", "can't breathe", "tense", "on edge"],
        "depression": ["depressed", "sad", "hopeless", "worthless", "empty", "tired", "exhausted", "no energy", "no motivation", "give up", "can't do this", "pointless"],
        "sadness": ["sad", "crying", "tears", "hurt", "unhappy", "down", "blue", "miserable", "heartbroken"],
        "loneliness": ["lonely", "alone", "isolated", "no one understands", "nobody", "no friends", "disconnected", "abandoned"],
        "anger": ["angry", "mad", "furious", "annoyed", "irritated", "frustrated", "hate", "rage"],
        "fear": ["afraid", "scared", "terrified", "frightened", "horrified", "dread", "panic"],
        "stress": ["stressed", "pressure", "overwhelmed", "too much", "can't cope", "falling apart", "burnout"],
        "relationship": ["boyfriend", "girlfriend", "husband", "wife", "partner", "family", "parents", "friend", "dating", "marriage", "ex"],
        "grief": ["death", "died", "lost", "passed away", "funeral", "mourning", "grief", "missing"],
        "self_harm": ["cut", "self harm", "burn", "hurt myself", "injure"]
    }
    
    for mood, keywords in mood_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return mood
    
    return None

def is_greeting(text):
    greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening", "howdy", "start"]
    return any(g in text.lower() for g in greetings)

def is_thanking(text):
    return any(t in text.lower() for t in ["thank", "thanks", "appreciate", "grateful", "ty"])

def is_goodbye(text):
    goodbyes = ["bye", "goodbye", "see you", "talk later", "gotta go", "have to go"]
    return any(g in text.lower() for g in goodbyes)

def is_how_are_you(text):
    return "how are you" in text.lower()

# ==================================================
# RESPONSE GENERATOR
# ==================================================
def generate_response(mood, conversation_stage=0):
    if mood in MOOD_RESPONSES:
        responses = MOOD_RESPONSES[mood]
        
        if conversation_stage == 0:
            return random.choice(responses["acknowledgment"])
        elif conversation_stage == 1:
            return random.choice(responses["exploration"])
        else:
            return random.choice(responses.get("support", responses["acknowledgment"]))
    
    return random.choice(DEFAULT_RESPONSES)

# ==================================================
# MAIN CHATBOT FUNCTION
# ==================================================
def chatbot_reply(user_input: str) -> str:
    global session_data
    
    if not user_input or not user_input.strip():
        return "I'm here whenever you're ready. Take your time."
    
    text = user_input.strip()
    lower_text = text.lower()
    
    # Track mood history
    current_mood = detect_mood(text)
    if current_mood:
        session_data["mood_history"].append(current_mood)
        session_data["last_mood"] = current_mood
    
    # Track topics
    session_data["topics_discussed"].append(text[:50])
    
    # Greeting
    if is_greeting(text):
        session_data["user_name"] = None
        return random.choice(GREETING_RESPONSES)
    
    # Thank you
    if is_thanking(text):
        return random.choice(THANK_YOU_RESPONSES)
    
    # Goodbye
    if is_goodbye(text):
        return "Take care of yourself. I'm always here if you need to talk. Goodbye!"
    
    # How are you (meta question)
    if is_how_are_you(text):
        return "I'm here and ready to listen. How are YOU doing? That's what matters."
    
    # Crisis response
    if current_mood == "crisis":
        return (
            "I can hear how much pain you're in, and I want you to know: YOUR LIFE MATTERS. "
            "What you're experiencing is real and valid. "
            "Please reach out for immediate support: Call or text 988 (Suicide & Crisis Lifeline) in the US. "
            "If you're outside the US, please search for crisis helplines in your country. "
            "You don't have to face this alone. Would you like to tell me what's been happening?"
        )
    
    # Severe distress
    if current_mood == "severe_distress":
        return (
            "I'm so sorry you're feeling this way. What you're experiencing sounds incredibly difficult. "
            "Please know that you are not alone, and there are people who want to help. "
            "I want to gently encourage you to reach out to someone who can support you - a friend, family member, or counselor. "
            "You matter. Would you like to tell me more about what's been happening?"
        )
    
    # Specific mood responses based on conversation depth
    if current_mood:
        stage = len(session_data["mood_history"]) % 3
        return generate_response(current_mood, stage)
    
    # Not sure what they means
    if len(text.split()) < 4 and "?" not in text:
        return random.choice(NOT_UNDERSTAND_RESPONSES)
    
    # Default - keep conversation going
    return random.choice(DEFAULT_RESPONSES)
