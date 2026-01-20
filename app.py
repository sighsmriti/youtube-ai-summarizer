import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai
import re
import requests
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import io

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="YouTube AI Summarizer",
    page_icon="🌸",
    layout="centered"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

/* Glass card */
.card {
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0px 8px 20px rgba(0,0,0,0.08);
    margin-bottom: 25px;
    background: rgba(255, 255, 255, 0.75);
    backdrop-filter: blur(12px);
}

/* Fade animation */
.fade-in {
    animation: fadeIn 0.7s ease-in-out;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Button style */
.stButton > button {
    border-radius: 12px;
    padding: 0.6rem 1rem;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.markdown("""
<h1 style='text-align:center;'>🌸 YouTube AI Summarizer</h1>
<p style='text-align:center; color:#6B7280;'>
Turn YouTube videos into beautiful AI summaries in seconds
</p>
""", unsafe_allow_html=True)

st.divider()

# ---------------- GEMINI CONFIG ----------------

GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("models/gemini-flash-latest")

# ---------------- FUNCTIONS ----------------

def extract_video_id(url):
    pattern = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(pattern, url)
    return match.group(1) if match else None


def get_transcript(video_id):
    api = YouTubeTranscriptApi()
    transcript_list = api.list(video_id)

    transcript = transcript_list.find_transcript(['en'])
    fetched = transcript.fetch()

    text = " ".join([item.text for item in fetched])
    return text


def get_video_info(url):
    api_url = f"https://www.youtube.com/oembed?url={url}&format=json"
    response = requests.get(api_url)
    data = response.json()

    return data["title"], data["thumbnail_url"]


def generate_pdf(summary_text):
    buffer = io.BytesIO()

    pdf = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()

    story = []
    paragraphs = summary_text.split("\n")

    for line in paragraphs:
        story.append(Paragraph(line, styles["BodyText"]))

    pdf.build(story)
    buffer.seek(0)

    return buffer


# ---------------- INPUT SECTION ----------------

st.subheader("✨ Paste Video Link")

col1, col2 = st.columns([3, 1])

with col1:
    url = st.text_input(
        "",
        placeholder="🔗 Paste YouTube video link here..."
    )

with col2:
    summary_type = st.selectbox(
        "Summary Mode",
        ["Short Summary", "Detailed Explanation", "Study Notes"]
    )

generate_btn = st.button("✨ Generate Summary", use_container_width=True)

# ---------------- MAIN LOGIC ----------------

if generate_btn:

    if not url:
        st.warning("Please enter a YouTube link")

    else:
        with st.spinner("✨ Generating AI summary..."):

            try:
                video_id = extract_video_id(url)

                transcript = get_transcript(video_id)

                title, thumbnail = get_video_info(url)

                # Prompt selection
                if summary_type == "Short Summary":
                    instruction = "Give a short and crisp summary in simple language."

                elif summary_type == "Detailed Explanation":
                    instruction = "Explain the content in detail in easy-to-understand language."

                else:
                    instruction = """
                    Convert this transcript into structured study notes with:
                    - Headings
                    - Bullet points
                    - Important concepts
                    - Key takeaways
                    """

                prompt = f"""
                {instruction}

                Transcript:
                {transcript}
                """

                response = model.generate_content(prompt)
                summary_text = response.text

                # ---------------- OUTPUT GLASS CARD ----------------

                st.markdown("<div class='card fade-in'>", unsafe_allow_html=True)

                st.image(thumbnail, width=700)

                st.markdown(f"### 🎬 {title}")

                st.markdown("#### 🧠 AI Generated Summary")
                st.write(summary_text)

                pdf_file = generate_pdf(summary_text)

                st.download_button(
                    "📥 Download Summary PDF",
                    data=pdf_file,
                    file_name="youtube_summary.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

                st.markdown("</div>", unsafe_allow_html=True)

            except Exception as e:
                st.error("❌ Something went wrong. Make sure the video has captions enabled.")
                st.error(str(e))


# ---------------- FOOTER ----------------

st.markdown("""
<hr>
<p style='text-align:center; color:#9CA3AF;'>
Built with 💗 using Gemini AI + Streamlit
</p>
""", unsafe_allow_html=True)
