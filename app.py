import streamlit as st
from groq import Groq
import json

st.set_page_config(
    page_title="AI Flashcard Generator",
    page_icon="🃏",
    layout="centered"
)

st.markdown("""
    <style>
    .stApp { background-color: #0f1117; }
    h1 { color: #00d4ff; text-align: center; }
    p { color: #888; text-align: center; }
    
    .flashcard {
        background-color: #1e1e2e;
        border-radius: 16px;
        padding: 30px;
        margin: 10px 0;
        border: 1px solid #00d4ff;
        cursor: pointer;
        min-height: 150px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
    }
    .flashcard-question {
        color: #00d4ff;
        font-size: 16px;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .flashcard-answer {
        color: #a6e3a1;
        font-size: 14px;
        margin-top: 10px;
    }
    .card-number {
        color: #888;
        font-size: 12px;
        margin-bottom: 8px;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1>🃏 AI Flashcard Generator</h1>", unsafe_allow_html=True)
st.markdown("<p>Enter any topic — AI generates flashcards for quick study</p>", unsafe_allow_html=True)
st.divider()

api_key = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=api_key)

col1, col2 = st.columns([3, 1])
with col1:
    topic = st.text_input("Enter a topic:", placeholder="e.g. Python Functions, Machine Learning, Newton's Laws")
with col2:
    num_cards = st.selectbox("Cards:", [5, 10, 15])

if st.button("🎴 Generate Flashcards", use_container_width=True):
    if topic:
        with st.spinner("Generating flashcards..."):
            prompt = f"""Generate {num_cards} flashcards about "{topic}".

Return ONLY a JSON array with no extra text, no markdown, no backticks.
Format exactly like this:
[
  {{"question": "What is X?", "answer": "X is..."}},
  {{"question": "What is Y?", "answer": "Y is..."}}
]

Make questions clear and answers concise (1-2 sentences max)."""

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a flashcard generator. Return only valid JSON arrays, nothing else."},
                    {"role": "user", "content": prompt}
                ]
            )

            raw = response.choices[0].message.content.strip()
            raw = raw.replace("```json", "").replace("```", "").strip()

            try:
                flashcards = json.loads(raw)
                st.session_state.flashcards = flashcards
                st.session_state.revealed = [False] * len(flashcards)
            except:
                st.error("Error generating flashcards. Please try again!")
    else:
        st.warning("Please enter a topic first!")

if "flashcards" in st.session_state:
    st.markdown(f"### 🃏 {len(st.session_state.flashcards)} Flashcards")
    st.markdown("<p>Click 'Reveal Answer' to see the answer!</p>", unsafe_allow_html=True)
    st.divider()

    for i, card in enumerate(st.session_state.flashcards):
        st.markdown(f"""
        <div class="flashcard">
            <div class="card-number">Card {i+1} of {len(st.session_state.flashcards)}</div>
            <div class="flashcard-question">❓ {card['question']}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(f"👁️ Reveal Answer", key=f"reveal_{i}"):
            st.session_state.revealed[i] = not st.session_state.revealed[i]

        if st.session_state.revealed[i]:
            st.markdown(f"""
            <div class="flashcard" style="border-color: #a6e3a1;">
                <div class="flashcard-answer">✅ {card['answer']}</div>
            </div>
            """, unsafe_allow_html=True)
        st.divider()

st.markdown("<p>Built by Rohit • Powered by Groq + Llama 3</p>", unsafe_allow_html=True)
