import streamlit as st
import api_client
import json

st.set_page_config(
    page_title="Personalized Networking Assistant",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        background-color: #0d6efd;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 24px;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #0b5ed7;
        transform: translateY(-2px);
    }
    .starter-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 15px;
        border-left: 5px solid #0d6efd;
    }
    .theme-badge {
        background: #e9ecef;
        color: #495057;
        padding: 5px 10px;
        border-radius: 15px;
        font-size: 14px;
        margin-right: 5px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤝 Personalized Networking Assistant")
st.markdown("Your AI-powered companion for professional and social networking.")

tab1, tab2, tab3 = st.tabs(["💡 Generate Starters", "🔍 Fact Verification", "📜 History & Feedback"])

with tab1:
    st.header("Scenario 1: Generating Smart Starters")
    st.markdown("Enter details about the event and your interests to get personalized conversation starters.")
    
    col1, col2 = st.columns(2)
    with col1:
        event_desc = st.text_area("Event Description", placeholder="e.g., AI for Sustainable Cities")
    with col2:
        interests = st.text_area("Your Interests", placeholder="e.g., climate change, urban planning")
        
    if st.button("Generate Starters"):
        if not event_desc or not interests:
            st.warning("Please fill in both fields.")
        else:
            with st.spinner("Extracting themes and generating starters (this may take a moment)..."):
                try:
                    result = api_client.generate_starters(event_desc, interests)
                    st.success("Generated Successfully!")
                    
                    st.subheader("Extracted Themes")
                    themes_html = "".join([f'<span class="theme-badge">{t}</span>' for t in result['themes']])
                    st.markdown(themes_html, unsafe_allow_html=True)
                    
                    st.subheader("Conversation Starters")
                    for i, starter in enumerate(result['starters']):
                        st.markdown(f'<div class="starter-card"><strong>{i+1}.</strong> {starter}</div>', unsafe_allow_html=True)
                    
                    st.session_state['last_history_id'] = result['history_id']
                    
                except Exception as e:
                    st.error(f"Failed to generate starters. Is the backend running? Error: {e}")
                    
    # Show feedback buttons for the most recently generated starters
    if 'last_history_id' in st.session_state:
        st.markdown("### Was this useful?")
        f_col1, f_col2 = st.columns([1, 10])
        with f_col1:
            if st.button("👍 Yes"):
                api_client.send_feedback(st.session_state['last_history_id'], True)
                st.toast("Feedback saved: Useful")
        with f_col2:
            if st.button("👎 No"):
                api_client.send_feedback(st.session_state['last_history_id'], False)
                st.toast("Feedback saved: Not Useful")

with tab2:
    st.header("Scenario 2: Quick Fact Verification")
    st.markdown("Search for a quick fact check using Wikipedia before you network.")
    
    query = st.text_input("Topic to verify", placeholder="e.g., blockchain in healthcare")
    if st.button("Fact Check"):
        if query:
            with st.spinner("Searching Wikipedia..."):
                try:
                    fact = api_client.fact_check(query)
                    st.markdown(f"### Results for: {fact['query']}")
                    st.info(fact['summary'])
                except Exception as e:
                    st.error(f"Error checking facts: {e}")
        else:
            st.warning("Please enter a topic.")

with tab3:
    st.header("Scenario 3: Reviewing Past Strategies")
    st.markdown("Review your past interactions and see which ones you marked as useful.")
    
    if st.button("Refresh History"):
        try:
            history = api_client.get_history()
            if not history:
                st.info("No history found yet.")
            for item in history:
                try:
                    themes_list = json.loads(item['themes'])
                    starters_list = json.loads(item['generated_starters'])
                except:
                    themes_list = []
                    starters_list = []
                
                with st.expander(f"Event: {item['event_description'][:30]}..."):
                    st.write(f"**Interests:** {item['interests']}")
                    st.write(f"**Themes:** {', '.join(themes_list)}")
                    st.write("**Starters:**")
                    for s in starters_list:
                        st.write(f"- {s}")
                    
                    status = "👍 Useful" if item['is_useful'] else "Not rated / 👎 Not Useful"
                    st.write(f"**Status:** {status}")
        except Exception as e:
            st.error(f"Error loading history: {e}")
