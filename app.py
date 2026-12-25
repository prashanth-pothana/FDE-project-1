
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import YoutubeLoader
from langchain.chat_models import init_chat_model

load_dotenv()

st.set_page_config(
    page_title="VEERA AI",
    page_icon="🎓",
    layout="centered"
)

# UI Styling
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #edf4ff, #ffffff);
    color: #123b75;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stMainBlockContainer"] {
    max-width: 850px;
    padding-top: 35px;
}

.brand {
    background: linear-gradient(120deg, #0b2854, #215ca8);
    padding: 30px;
    border-radius: 16px;
    box-shadow: 0 8px 25px #123b7525;
}

.brand h1 {
    color: white !important;
    font-size: 38px;
    margin: 0;
}

.brand p {
    color: #dbeafe !important;
    margin: 0;
}

.hero {
    text-align: center;
    padding: 25px 10px;
}

.hero p {
    color: #475569 !important;
    font-size: 18px;
    margin: 0;
}

.stTextInput label p {
    color: #123b75 !important;
    font-weight: 600;
}

.stTextInput input {
    background: white !important;
    color: #123b75 !important;
    border-radius: 10px;
    padding: 14px;
    caret-color: #123b75;
}

.stTextInput input::placeholder {
    color: #64748b !important;
    opacity: 1;
}

.stButton {
    width: 100%;
}

.stButton button {
    background: linear-gradient(90deg, #123b75, #2563eb);
    color: white !important;
    width: 100% !important;
    border: none;
    border-radius: 10px;
    padding: 14px;
    font-weight: 600;
}

.stButton button p {
    color: white !important;
    font-size: 17px;
    font-weight: 600;
}

.stButton button:hover {
    background: #0b2854;
    color: white !important;
}

[data-testid="stMarkdownContainer"] {
    color: #123b75;
}

[data-testid="stHeading"] h3 {
    color: #123b75 !important;
}

[data-testid="stSpinner"] p {
    color: #123b75 !important;
}

.footer {
    width: 100%;
    box-sizing: border-box;
    text-align: center !important;
    border-top: 1px solid #cbd5e1;
    margin-top: 35px;
    padding: 25px 0;
}

.footer p {
    text-align: center !important;
    margin: 0;
    padding: 0;
}

.footer .inspired {
    font-size: 12px;
    letter-spacing: 2px;
    color: #64748b !important;
}

.footer .trainer {
    font-size: 28px;
    font-weight: 700;
    color: #123b75 !important;
    margin: 8px 0;
}

.footer .role {
    font-size: 16px;
    color: #475569 !important;
}

.footer .developer {
    font-size: 13px;
    color: #64748b !important;
    margin-top: 20px;
}

</style>
""", unsafe_allow_html=True)


# Brand Header
st.markdown("""
<div class="brand">
<h1>VEERA AI</h1>
<p>YouTube Video Intelligence</p>
</div>
<div class="hero">
<p>Transform YouTube videos into meaningful AI summaries.</p>
</div>
""", unsafe_allow_html=True)


# User Input
video_url = st.text_input(
    "YouTube Video URL",
    placeholder="Paste your YouTube link here..."
)


# Generate Summary
if st.button("✦ Generate Summary", use_container_width=True):

    st.session_state.pop("summary", None)

    if not video_url.strip():

        st.warning("Please enter a YouTube video URL.")

    else:

        try:

            with st.spinner("Analyzing your video. Please wait..."):

                import requests
                from types import SimpleNamespace

                result = requests.get(
                    "https://api.supadata.ai/v1/transcript",
                    headers={"x-api-key": st.secrets["SUPADATA_API_KEY"]},
                    params={"url": video_url, "text": "true", "mode": "native"},
                    timeout=60
                )
                result.raise_for_status()
                content = result.json().get("content")
                docs = [SimpleNamespace(page_content=content)] if content else []

                if not docs:

                    st.warning("No transcript available for this video.")

                else:

                    groq = init_chat_model(
                        "openai/gpt-oss-20b",
                        model_provider="groq"
                    )

                    transcript = docs[0].page_content[:5000]

                    prompt = f"""
                    Summarize the following transcript excerpt
                    in 5 clear and meaningful points.

                    Use simple language.
                    Give each point a short heading.
                    Focus on the important information.

                    {transcript}
                    """

                    response = groq.invoke(prompt)

                    st.session_state["summary"] = response.content
        
        except Exception as e:
            st.error(f"Error: {type(e).__name__}")


# Summary Section
with st.container(border=True):

    st.subheader("✦ AI Summary")

    if "summary" in st.session_state:

        st.markdown(st.session_state["summary"])
        st.caption("Summary based on the first 5,000 transcript characters.")

    else:

        st.markdown("Your AI-generated summary will appear here.")


# Tribute and Developer Credit
st.markdown("""
<div class="footer">
<p class="inspired">INSPIRED BY</p>
<p class="trainer">VEERA</p>
<p class="role">Forward Deployed Engineer</p>
<p class="developer">Developed by Prashanth | FDE Student</p>
</div>
""", unsafe_allow_html=True)
