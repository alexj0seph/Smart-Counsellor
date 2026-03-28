import pandas as pd
import re
import random
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==================================================
# ENHANCED COUNSELING CHATBOT WITH DATASET INTEGRATION
# ==================================================

# Session memory
session_data = {
    "user_name": None,
    "mood_history": [],
    "topics_discussed": [],
    "last_mood": None
}

# ==================================================
# PATH SETUP
# ==================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGINAL_CSV_PATH = os.path.join(BASE_DIR, "counselchat-data.csv")
NEW_TRAIN_CSV_PATH = os.path.join(BASE_DIR, "train.csv")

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
            "I hear you, and it's completely normal to feel this way. Anxiety can feel like a heavy weight, and I'm really glad you shared this with me. What's been the most difficult part of this feeling lately?",
            "Thank you for being so open. Anxiety is incredibly tough to manage, but you're not alone in this. I'm right here with you. Can you tell me more about when these feelings usually start?",
            "It sounds like you're carrying a lot right now. Anxiety can be so overwhelming, but please know your feelings are valid. How does this anxiety show up for you physically?",
            "I can really hear the stress in your words. It makes total sense that you'd feel this way given what you're facing. What do you think your anxiety is trying to tell you right now?"
        ],
        "exploration": [
            "I'm curious to hear more about what's been triggering these anxious thoughts. Is there a specific situation that feels particularly heavy today?",
            "Exploring the roots of our anxiety can be hard but so helpful. When you look back, when did you first notice this feeling starting to grow?",
            "I'm listening closely. What do you think is at the heart of this worry right now?",
            "It sounds so challenging. What are some of the thoughts that race through your mind when the anxiety feels strongest?"
        ],
        "coping": [
            "You've shown so much strength just by talking about this. Have you found any small moments of peace or anything that helps quiet the noise, even just for a minute?",
            "In times like this, being gentle with yourself is so important. What's one small thing you could do today that feels like it's just for you?",
            "Grounding ourselves can sometimes help when things feel like they're spinning. Have you ever tried something like focusing on your breath or your surroundings?",
            "I'm here to support you. Is there anything that has helped you feel even a little bit more in control in the past?"
        ]
    },
    "depression": {
        "acknowledgment": [
            "I'm so sorry you're going through this. It sounds incredibly heavy, and I want you to know that I'm truly here for you. What feels the hardest to carry right now?",
            "Thank you for trusting me with these feelings. It takes so much courage to talk about this when things feel so dark. How long have you been feeling this weight on your shoulders?",
            "I can hear how much pain you're in, and my heart goes out to you. You're not alone, even when it feels like you are. What's one thing you wish someone understood about how you're feeling?",
            "This sounds so deeply difficult. I'm here to listen without judgment, for as long as you need. What does your world feel like to you on days like today?"
        ],
        "exploration": [
            "I want to understand your experience better. What does this sadness feel like in your day-to-day life?",
            "It sounds like a very lonely place to be. Have you noticed any patterns in when these feelings feel most intense?",
            "I'm listening. What do you think has been contributing most to this feeling of heaviness lately?",
            "Sharing these things can be a big step. What's something that has been on your mind a lot recently that feels related to this?"
        ],
        "coping": [
            "When things feel this way, even the smallest step is a huge victory. Is there anything, no matter how tiny, that has felt even slightly doable today?",
            "I'm here with you. Have you been able to share any of this with someone in your life, or do you feel like you're carrying it all on your own?",
            "Self-compassion is so vital right now. What would you say to a dear friend if they were feeling exactly how you are feeling?",
            "I want to support you in any way I can. What's one small thing we could talk about that might make this hour feel a little lighter?"
        ]
    },
    "stress": {
        "acknowledgment": [
            "It sounds like you're being pulled in a dozen different directions. That much pressure is so hard to handle. What's been the biggest source of stress for you lately?",
            "I can hear how much is on your plate right now. It's no wonder you're feeling this way. How has all this stress been affecting your sleep or your energy?",
            "You're dealing with so much, and it's okay to feel overwhelmed by it. I'm glad you're here to talk about it. If you could change just one small thing about your current situation, what would it be?",
            "That sounds like an incredible amount for one person to manage. I'm here to help you unpack some of that. What's the very first thing that comes to mind when you think about why you're so stressed?"
        ],
        "exploration": [
            "When did you first start to feel like things were becoming too much to handle?",
            "I'm listening. How do you find yourself reacting when the stress feels like it's at its peak?",
            "It sounds like a lot. What parts of your life feel most impacted by this stress right now?",
            "I want to help you sort through this. What feels like the 'biggest' piece of the puzzle that's weighing you down?"
        ],
        "coping": [
            "Even in the middle of all this, taking a breath for yourself is so important. What's one small thing you've done for yourself today, even if it was just for a minute?",
            "Sometimes breaking things down into tiny pieces can help. What's one thing on your list that feels the most manageable right now?",
            "You don't have to carry all of this alone. Who is someone in your life you feel like you can really talk to when things get this intense?",
            "I'm here for you. What's something that has helped you regain a sense of calm in the past when things were this busy?"
        ]
    },
    "relationship": {
        "acknowledgment": [
            "Relationship challenges can be so deeply painful. It sounds like you're going through a lot of heart-heavy stuff. What's been the most difficult part of the situation with them?",
            "I hear how much this is hurting you. Relationships are so central to our lives, so when they're tough, everything feels tough. How are you feeling about yourself in the midst of all this?",
            "Thank you for sharing this with me. It takes a lot to talk about relationship struggles. What's a recent moment that really highlighted how difficult things have become?",
            "That sounds like such a complicated and painful situation. I'm here to listen as you work through it. How would you describe the way you're feeling about the relationship right now?"
        ],
        "exploration": [
            "I want to understand the dynamic better. What do you feel is the biggest source of tension between you two right now?",
            "It sounds like things have been hard for a while. When did you first notice that things were starting to shift in this direction?",
            "I'm listening. What do you find yourself wishing they understood about your perspective?",
            "Sharing this is a big step. What are your hopes for how this situation might eventually be resolved?"
        ],
        "coping": [
            "In the middle of relationship stress, looking after your own heart is so important. What's something you've done to take care of yourself today?",
            "Boundaries and communication are so tough but so vital. Have you felt able to express any of what you've told me to them directly?",
            "You deserve to feel supported and heard. Who are the people in your life who make you feel most like yourself right now?",
            "I'm here to help you think this through. What's one thing you need for your own peace of mind right now, regardless of what they do?"
        ]
    }
}

# ==================================================
# DATASET-BASED RESPONSES
# ==================================================
dataset_responses = []
dataset_questions = []

print("Loading enhanced counseling datasets...")

# Load new training dataset
try:
    train_data = pd.read_csv(NEW_TRAIN_CSV_PATH)
    
    # Clean the data
    train_data['Context'] = train_data['Context'].astype(str).apply(lambda x: re.sub(r'<[^>]+>', '', x))
    train_data['Response'] = train_data['Response'].astype(str).apply(lambda x: re.sub(r'<[^>]+>', '', x))
    
    # Filter out empty entries
    train_data = train_data[
        (train_data['Context'].str.strip() != "") &
        (train_data['Response'].str.strip() != "")
    ]
    
    dataset_questions = train_data['Context'].tolist()
    dataset_responses = train_data['Response'].tolist()
    print(f"Loaded {len(dataset_questions)} professional counseling responses")
except Exception as e:
    print(f"Error loading training dataset: {e}")

# Initialize TF-IDF if we have dataset data
if dataset_questions:
    print("Training TF-IDF model on professional responses...")
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 3),
        max_features=15000,
        min_df=1,
        max_df=0.8
    )
    question_vectors = vectorizer.fit_transform(dataset_questions)
    print("Professional response model ready!")
else:
    vectorizer = None
    question_vectors = None

# ==================================================
# ENHANCED RESPONSE GENERATION
# ==================================================
def get_dataset_response(user_input: str) -> str:
    """Get response from professional counseling dataset"""
    if not vectorizer or not dataset_questions:
        return None
    
    try:
        # Transform user input
        user_vec = vectorizer.transform([user_input])
        similarities = cosine_similarity(user_vec, question_vectors)[0]
        
        # Get best match
        if similarities.max() >= 0.35:  # Higher threshold (0.35) for better accuracy
            best_idx = similarities.argmax()
            response = dataset_responses[best_idx]
            
            # Make professional responses more conversational and empathetic
            if len(response) > 150:
                sentences = [s.strip() for s in response.split('.') if s.strip()]
                if len(sentences) > 2:
                    shortened = '. '.join(sentences[:2]).strip()
                    if shortened and shortened[-1] != '.':
                        shortened += '.'
                    # Add warmth and a reflective question
                    final_resp = f"I was reading something that might relate to what you're saying: {shortened} I'm wondering, does that perspective resonate with you at all?"
                    return final_resp
                return response
            
            # Wrap shorter responses with more empathy
            if response.startswith('I ') or response.startswith('I\''):
                return f"I hear you. {response} How are you feeling about that right now?"
            else:
                personal_resp = response
                if response.startswith('You '):
                    personal_resp = response
                elif 'you should' in response.lower():
                    personal_resp = response.replace('you should', 'you might want to consider')
                elif 'it is important' in response.lower():
                    personal_resp = response.replace('it is important', 'it can be really helpful')
                
                return f"That makes a lot of sense. {personal_resp} Does that feel like something that could be helpful to explore further?"
    except Exception as e:
        print(f"Dataset response error: {e}")
    
    return None

# ==================================================
# MOOD DETECTION
# ==================================================
def detect_mood(text: str) -> str:
    text = text.lower()
    
    # Crisis detection
    for pattern in CRISIS_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return "crisis"
    
    # Severe distress
    for pattern in SEVERE_DISTRESS_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return "severe_distress"
    
    # Specific mood categories
    mood_keywords = {
        "anxiety": ["anxious", "panic", "worried", "nervous", "overwhelmed", "fear", "scared", "racing heart"],
        "depression": ["depressed", "sad", "hopeless", "empty", "numb", "no energy", "can't get out of bed"],
        "stress": ["stressed", "overwhelmed", "burned out", "too much", "pressure", "can't cope"],
        "relationship": ["relationship", "partner", "husband", "wife", "boyfriend", "girlfriend", "friend", "family"]
    }
    
    for mood, keywords in mood_keywords.items():
        if any(keyword in text for keyword in keywords):
            return mood
    
    return None

# ==================================================
# CONVERSATION HELPERS
# ==================================================
GREETING_RESPONSES = [
    "Hey there! I'm so glad you reached out. How are you doing today?",
    "Hi! I'm here and ready to listen. What's been on your mind lately?",
    "Hello! It's good to see you again. Thanks for reaching out. What's been going on in your world?",
    "Hey! I've been thinking about you. I'm glad you're here. How can I help you today?"
]

THANK_YOU_RESPONSES = [
    "Of course! I'm truly happy to be here for you. What else is on your heart?",
    "You're so welcome. That's exactly what I'm here for. Is there something else you'd like to share?",
    "Anytime. I'm always happy to listen and support you. What's the next thing on your mind?",
    "No problem at all. I value our conversation. What else has been happening?"
]

NOT_UNDERSTAND_RESPONSES = [
    "I really want to make sure I understand you correctly because what you're saying is important. Could you tell me a little bit more about that?",
    "I'm listening closely, but I want to make sure I'm following you. Could you explain that in a different way so I can support you better?",
    "I'm here with you, and I want to get this right. Help me understand—what's been on your mind regarding this?",
    "I hear you, but I'd love to hear more so I can really be there for you. What more can you say about that?"
]

DEFAULT_RESPONSES = [
    "I hear you, and I'm listening. Tell me more about how that's been affecting you?",
    "That sounds like it carries a lot of weight. How are you feeling as you talk about it?",
    "Thank you for sharing that with me. What's been on your mind since that happened?",
    "I'm right here with you. What would feel most helpful to talk through right now?",
    "I can tell this is important. Let's talk more about this—what else are you feeling?"
]

def is_greeting(text: str) -> bool:
    greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]
    return any(greeting in text.lower() for greeting in greetings)

def is_thanking(text: str) -> bool:
    thanks = ["thank", "thanks", "appreciate", "grateful"]
    return any(thank in text.lower() for thank in thanks)

def is_goodbye(text: str) -> bool:
    goodbyes = ["bye", "goodbye", "see you", "later", "good night"]
    return any(goodbye in text.lower() for goodbye in goodbyes)

def is_how_are_you(text: str) -> bool:
    patterns = ["how are you", "how do you feel", "how's it going"]
    return any(pattern in text.lower() for pattern in patterns)

def get_language_switch(text: str) -> str:
    """Detect if the user wants to switch languages. Returns 'ml' or 'en' or None."""
    text = text.lower()
    malayalam_cmds = [
        "talk in malayalam", "speak in malayalam", "malayalam samsariku", 
        "switch to malayalam", "malayalam talk", "in malayalam"
    ]
    english_cmds = [
        "talk in english", "speak in english", "english samsariku", 
        "switch to english", "english talk", "in english"
    ]
    
    if any(cmd in text for cmd in malayalam_cmds):
        return 'ml'
    if any(cmd in text for cmd in english_cmds):
        return 'en'
    return None

def generate_response(mood: str, stage: int) -> str:
    """Generate response based on mood and conversation stage"""
    if mood not in MOOD_RESPONSES:
        return random.choice(DEFAULT_RESPONSES)
    
    stages = ["acknowledgment", "exploration", "coping"]
    stage_key = stages[stage]
    
    responses = MOOD_RESPONSES[mood].get(stage_key, MOOD_RESPONSES[mood]["acknowledgment"])
    return random.choice(responses)

# ==================================================
# MAIN ENHANCED CHATBOT FUNCTION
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
    
    # Language switch detection
    lang_switch = get_language_switch(text)
    if lang_switch == 'ml':
        return "ശരി, ഇനി മുതൽ ഞാൻ മലയാളത്തിൽ സംസാരിക്കാം. നമുക്ക് എന്തിനെക്കുറിച്ചാണ് സംസാരിക്കേണ്ടത്? (Okay, I will speak in Malayalam from now on. What should we talk about?)"
    if lang_switch == 'en':
        return "Sure, I'll switch back to English now. What's on your mind? I'm here to listen."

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
            "I can hear how much pain you're in, and I want you to know - you matter so much. "
            "What you're feeling is real, and you don't have to go through this alone. "
            "Please reach out for help right now: Call or text 988 anytime - they're there 24/7. "
            "If you're outside the US, please search for crisis helplines in your country. "
            "I'm here with you. Can you tell me what's been happening?"
        )
    
    # Severe distress
    if current_mood == "severe_distress":
        return (
            "I'm so sorry you're feeling this way. That sounds incredibly hard. "
            "Please know you're not alone in this, and there are people who want to help. "
            "I really encourage you to reach out to someone - a friend, family member, or counselor. "
            "You matter so much. Would you tell me more about what's been going on?"
        )
    
    # Try dataset response first for professional counseling responses
    dataset_response = get_dataset_response(text)
    if dataset_response and len(dataset_response.strip()) > 50:  # Ensure meaningful response
        return dataset_response
    
    # Specific mood responses based on conversation depth
    if current_mood:
        stage = len(session_data["mood_history"]) % 3
        return generate_response(current_mood, stage)
    
    # Not sure what they mean
    if len(text.split()) < 4 and "?" not in text:
        return random.choice(NOT_UNDERSTAND_RESPONSES)
    
    # Default - keep conversation going
    return random.choice(DEFAULT_RESPONSES)
