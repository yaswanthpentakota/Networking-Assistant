import wikipediaapi
from transformers import pipeline

# Initialize pipelines lazily to save startup time if needed, but for simplicity we do it here.
# For DistilBERT theme extraction, we use zero-shot classification
try:
    theme_extractor = pipeline(
        "zero-shot-classification", 
        model="typeform/distilbert-base-uncased-mnli"
    )
except Exception as e:
    theme_extractor = None
    print(f"Failed to load DistilBERT: {e}")

try:
    generator = pipeline(
        "text-generation", 
        model="distilgpt2"
    )
except Exception as e:
    generator = None
    print(f"Failed to load GPT-2: {e}")

wiki_wiki = wikipediaapi.Wikipedia(
    user_agent='PersonalizedNetworkingAssistant/1.0 (Contact: demo@example.com)',
    language='en'
)

def extract_themes(text: str, candidate_themes: list = None) -> list:
    if candidate_themes is None:
        candidate_themes = [
            "Artificial Intelligence", "Sustainability", "Climate Change",
            "Urban Planning", "Healthcare", "Blockchain", "Finance", 
            "Education", "Technology", "Business", "Startups"
        ]
    
    if not theme_extractor:
        return ["Technology", "Networking"] # Fallback

    try:
        result = theme_extractor(text, candidate_themes, multi_label=True)
        # return top 2 themes
        themes = [label for label, score in zip(result['labels'], result['scores']) if score > 0.5][:2]
        if not themes:
            themes = result['labels'][:2]
        return themes
    except Exception as e:
        print(f"Theme extraction error: {e}")
        return ["Technology", "Networking"]

def generate_starters(event_description: str, interests: str, themes: list) -> list:
    if not generator:
        return ["What brings you to this event?", "How do you feel about the topics discussed today?"]
    
    prompt = f"Event: {event_description}. Interests: {interests}. Themes: {', '.join(themes)}. Conversation starters:"
    
    try:
        results = generator(prompt, max_new_tokens=40, num_return_sequences=1, truncation=True)
        generated_text = results[0]['generated_text']
        
        # Simple parsing to get sentences
        generated_text = generated_text.replace(prompt, "").strip()
        sentences = [s.strip() + "?" for s in generated_text.split("?") if s.strip()]
        
        # Clean up and ensure we return at least 2 starters
        starters = sentences[:3]
        if not starters:
            starters = ["Could you share your thoughts on the event's main themes?", "What project are you currently working on?"]
        return starters
    except Exception as e:
        print(f"Generation error: {e}")
        return ["What brings you to this event?", "How do you feel about the topics discussed today?"]

def fact_check(query: str) -> str:
    try:
        page = wiki_wiki.page(query)
        if page.exists():
            return page.summary[0:500] + "..." # return first 500 chars
        else:
            return "No reliable information found on Wikipedia for this topic."
    except Exception as e:
        print(f"Fact-check error: {e}")
        return "Error fetching information."
