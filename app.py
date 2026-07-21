import streamlit as st
import time
from datetime import datetime
import base64

st.set_page_config(page_title="Transportation SDL Learning", layout="centered")

# ============================================================
# WORD LIST
# ============================================================
WORDS = [
    {"word": "bus", "picture": "🚌"},
    {"word": "train", "picture": "🚆"},
    {"word": "tram", "picture": "🚋"},
    {"word": "minibus", "picture": "🚐"},
    {"word": "taxi", "picture": "🚕"},
]

# ============================================================
# SESSION STATE INIT
# ============================================================
def init_state():
    if "page" not in st.session_state:
        st.session_state.page = "start"

    if "student" not in st.session_state:
        st.session_state.student = {"first": "", "cls": "", "number": ""}

    if "start_time" not in st.session_state:
        st.session_state.start_time = None

    if "reading_index" not in st.session_state:
        st.session_state.reading_index = 0

    if "read_counts" not in st.session_state:
        st.session_state.read_counts = []

    if "spelling_index" not in st.session_state:
        st.session_state.spelling_index = 0

    if "spelling_round" not in st.session_state:
        st.session_state.spelling_round = 1

    if "revealed_letters" not in st.session_state:
        st.session_state.revealed_letters = []

    if "letter_hints_used" not in st.session_state:
        st.session_state.letter_hints_used = 0

    if "listen_clicks" not in st.session_state:
        st.session_state.listen_clicks = 0

    if "attempts" not in st.session_state:
        st.session_state.attempts = 0

    if "round_data" not in st.session_state:
        st.session_state.round_data = []

    if "all_rounds" not in st.session_state:
        st.session_state.all_rounds = []

    if "total_attempts" not in st.session_state:
        st.session_state.total_attempts = 0

    if "total_correct" not in st.session_state:
        st.session_state.total_correct = 0


init_state()

# ============================================================
# START PAGE
# ============================================================
def start_page():
    st.title("🚌 Transportation SDL Learning")

    first = st.text_input("First Name")
    cls = st.text_input("Class (e.g. 2A)")
    number = st.text_input("Class Number")

    if st.button("Start Session"):
        if first and cls and number:
            st.session_state.student = {"first": first, "cls": cls, "number": number}
            st.session_state.start_time = datetime.now()
            st.session_state.page = "menu"
            st.rerun()
        else:
            st.error("Please fill in all fields.")


# ============================================================
# MENU
# ============================================================
def menu_page():
    st.header(f"Hi {st.session_state.student['first']} 👋")
    st.subheader("Choose your activity")

    if st.button("📖 Reading"):
        st.session_state.page = "reading"
        st.rerun()

    if st.button("✏️ Spelling"):
        st.session_state.page = "spelling"
        st.rerun()


# ============================================================
# READING MODE
# ============================================================
def reading_page():
    idx = st.session_state.reading_index

    if idx >= len(WORDS):
        st.success("✅ Reading Complete!")
        if st.button("Continue to Spelling"):
            st.session_state.page = "spelling"
            st.rerun()
        return

    word_data = WORDS[idx]

    st.progress(idx / len(WORDS))
    st.header(word_data["picture"])
    st.subheader(word_data["word"])

    if st.button("I read it aloud!"):
        if len(st.session_state.read_counts) <= idx:
            st.session_state.read_counts.append(1)
        else:
            st.session_state.read_counts[idx] += 1
        st.rerun()

    count = (
        st.session_state.read_counts[idx]
        if len(st.session_state.read_counts) > idx
        else 0
    )

    st.write(f"Read aloud count: **{count}**")

    if st.button("Next Word"):
        st.session_state.reading_index += 1
        st.rerun()


# ============================================================
# SPELLING MODE
# ============================================================
def build_letter_spaces(word):
    display = ""
    for i, letter in enumerate(word):
        if i in st.session_state.revealed_letters:
            display += letter + " "
        else:
            display += "_ "
    return display


def spelling_page():
    idx = st.session_state.spelling_index

    if idx >= len(WORDS):
        st.success("✅ Spelling Round Complete!")

        if st.button("Retry Full Round"):
            st.session_state.spelling_round += 1
            st.session_state.spelling_index = 0
            st.session_state.round_data = []
            st.rerun()

        if st.button("Finish Session"):
            st.session_state.page = "report"
            st.rerun()
        return

    word_data = WORDS[idx]
    word = word_data["word"]

    st.progress(idx / len(WORDS))
    st.header(word_data["picture"])
    st.subheader(build_letter_spaces(word))

    answer = st.text_input("Type the word")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔊 Listen"):
            st.session_state.listen_clicks += 1
            st.info(f"The word is: {word}")

    with col2:
        if st.button("💡 Letter Hint"):
            if st.session_state.letter_hints_used < 2:
                st.session_state.revealed_letters.append(
                    st.session_state.letter_hints_used
                )
                st.session_state.letter_hints_used += 1
                st.rerun()

    if st.button("Check Answer"):
        st.session_state.attempts += 1
        st.session_state.total_attempts += 1

        if answer.lower().strip() == word:
            st.success("✅ Correct!")
            st.session_state.total_correct += 1

            st.session_state.round_data.append(
                {
                    "word": word,
                    "attempts": st.session_state.attempts,
                    "listen": st.session_state.listen_clicks,
                    "letter_hints": st.session_state.letter_hints_used,
                }
            )

            # reset word tracking
            st.session_state.spelling_index += 1
            st.session_state.revealed_letters = []
            st.session_state.letter_hints_used = 0
            st.session_state.listen_clicks = 0
            st.session_state.attempts = 0
            st.rerun()
        else:
            st.error("Not quite right. Try again!")


# ============================================================
# REPORT
# ============================================================
def report_page():
    st.title("🏆 Session Complete")

    total_time = int((datetime.now() - st.session_state.start_time).total_seconds() / 60)
    accuracy = (
        round((st.session_state.total_correct / st.session_state.total_attempts) * 100)
        if st.session_state.total_attempts > 0
        else 0
    )

    st.write(f"**Student:** {st.session_state.student['first']}")
    st.write(f"**Class:** {st.session_state.student['cls']}")
    st.write(f"**Time Spent:** {total_time} minutes")
    st.write(f"**Accuracy:** {accuracy}%")

    html = f"""
    <html>
    <body>
    <h2>Transportation SDL Report</h2>
    <p>Name: {st.session_state.student['first']}</p>
    <p>Class: {st.session_state.student['cls']}</p>
    <p>Total Time: {total_time} minutes</p>
    <p>Accuracy: {accuracy}%</p>
    </body>
    </html>
    """

    b64 = base64.b64encode(html.encode()).decode()
    href = f'<a href="data:text/html;base64,{b64}" download="SDL_Report.html">Download Report</a>'
    st.markdown(href, unsafe_allow_html=True)


# ============================================================
# ROUTER
# ============================================================
if st.session_state.page == "start":
    start_page()
elif st.session_state.page == "menu":
    menu_page()
elif st.session_state.page == "reading":
    reading_page()
elif st.session_state.page == "spelling":
    spelling_page()
elif st.session_state.page == "report":
    report_page()