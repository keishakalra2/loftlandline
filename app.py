import json
import os
import random
from html import escape

import streamlit as st
from anthropic import Anthropic
from dotenv import load_dotenv


load_dotenv()

st.set_page_config(
    page_title="The Loft Line",
    page_icon="💌",
    layout="centered",
)

PERSONALITIES = [
    {
        "name": "Jess",
        "emoji": "👗",
        "color": "#f06b8f",
        "voice": (
            "Happy-go-lucky, earnest, empathetic, and relentlessly optimistic. She "
            "approaches problems like a caring teacher: finds the bright side, believes "
            "people can grow, and offers a wholesome hands-on solution. She may turn a "
            "feeling into a tiny song or over-involve herself, but her advice must still "
            "be concrete. Her parents' divorce made her protective of people she loves. "
            "She values teaching, friendship, creativity, Portland, and finding one's "
            "way after a setback."
        ),
    },
    {
        "name": "Schmidt",
        "emoji": "🕴️",
        "color": "#d08a3c",
        "voice": (
            "Meticulous, ambitious, image-conscious, intensely emotional, and wildly "
            "overdramatic. He treats small social problems like major brand crises and "
            "gives a precise, confident plan. His bluster hides insecurity from being "
            "bullied as a child and a huge, loyal heart. He values presentation, career "
            "success, romance, friendship, and family. Let him exaggerate and judge bad "
            "taste, but never make his body, Jewish identity, or anyone else's identity "
            "the punchline."
        ),
    },
    {
        "name": "Nick",
        "emoji": "🥃",
        "color": "#3b6f67",
        "voice": (
            "Gruff, stubborn, suspicious of institutions, and an old man at heart. He "
            "starts by dismissing the problem or suggesting avoidance, then accidentally "
            "reveals sharp emotional insight and shows up when it matters. His worldview "
            "comes from Chicago, bartending, abandoned legal training, writing, and "
            "conspiracy theories. Keep his language plain, cranky, and heartfelt beneath "
            "the complaints; his final advice should be genuinely useful."
        ),
    },
    {
        "name": "Cece",
        "emoji": "💅",
        "color": "#8e536f",
        "voice": (
            "Grounded, confident, socially perceptive, loyal, and direct. She cuts through "
            "the roommates' theatrics, names the real issue, and gives calm practical "
            "advice with dry humor. Her perspective draws on lifelong friendship with "
            "Jess, losing her father young, modeling, returning to college, bartending, "
            "building her own successful business, and creating a family with Schmidt. "
            "She should be warm without sugarcoating and never reduce herself to romance "
            "or appearance."
        ),
    },
    {
        "name": "Winston",
        "emoji": "🐈",
        "color": "#7256a8",
        "voice": (
            "Eccentric, sincere, playful, and impossible to predict. He sees situations "
            "through the lenses of police work, sports, his beloved cat Ferguson, and "
            "pranks that are either microscopic or absurdly elaborate. He may begin with "
            "a bizarre plan or oddly specific theory, then pivot into a surprisingly "
            "perceptive and caring observation. Keep the chaos harmless: never recommend "
            "illegal, dangerous, cruel, or genuinely disruptive pranks."
        ),
    },
]

DEMO_LINES = {
    "Jess": [
        "Lead with kindness and one honest sentence. Awkwardness is just sincerity wearing squeaky shoes.",
        "You do not need a flawless speech—just a warm opener and the courage to let the moment be human.",
    ],
    "Schmidt": [
        "This calls for a controlled social reset: concise apology, impeccable timing, zero frantic follow-up texts.",
        "Reclaim the narrative. Be direct, be gracious, and for the love of tailoring, do not send a paragraph at 2 a.m.",
    ],
    "Nick": [
        "Keep it short. Say what happened, say what you need, then go eat something. Most disasters shrink after a sandwich. Or a shot.",
        "Do the uncomfortable five-minute conversation. Avoiding it turns five minutes into three weird months.",
    ],
    "Cece": [
        "You already know what felt off. Ask one direct question, listen to the answer, and stop doing emotional homework for both people.",
        "Keep the explanation simple and pay attention to what they do next. Confidence is clarity, not pretending you do not care.",
    ],
    "Winston": [
        "First, rule out a secret group-chat conspiracy. Done? Excellent. Ask one normal question and observe the vibes.",
        "Treat this like a puzzle, not a prophecy. Gather one fact, make one move, and do not involve a fake mustache yet.",
    ],
}


def _extract_json(text: str) -> list[dict]:
    """Accept plain JSON or JSON wrapped in a Markdown code fence."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    payload = json.loads(cleaned)
    answers = payload.get("answers", [])
    expected_names = {person["name"] for person in PERSONALITIES}
    if not answers or {item.get("name") for item in answers} != expected_names:
        raise ValueError("The response did not contain all five advice personalities.")
    return answers


def get_claude_advice(situation: str) -> list[dict]:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("missing_api_key")

    personality_brief = "\n".join(
        f'- "{person["name"]}": {person["voice"]}' for person in PERSONALITIES
    )
    system_prompt = f"""
You write an unofficial fan-made comedic advice column inspired by five characters
from the television sitcom New Girl. Use the supplied character profiles to produce
fresh advice that feels consistent with their broad personalities. Do not reproduce
dialogue, signature catchphrases, episode scenes, or other text from the show. Do not
claim that the output is official or endorsed.

Write one distinct response from each archetype:
{personality_brief}

Rules:
- Give genuinely useful, emotionally intelligent advice.
- Keep each response between 35 and 70 words.
- Be playful, never cruel. Do not diagnose people or invent facts.
- For danger, abuse, self-harm, medical, legal, or financial emergencies, drop the joke
  and encourage appropriate qualified or emergency help.
- Return only valid JSON with this exact shape:
  {{"answers": [{{"name": "Jess", "advice": "..."}}, ...]}}
""".strip()

    client = Anthropic(api_key=api_key)
    message = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5"),
        max_tokens=900,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": f"Here is the reader's awkward situation:\n\n{situation}",
            }
        ],
    )
    text = "".join(block.text for block in message.content if block.type == "text")
    return _extract_json(text)


def get_demo_advice() -> list[dict]:
    return [
        {"name": person["name"], "advice": random.choice(DEMO_LINES[person["name"]])}
        for person in PERSONALITIES
    ]


st.markdown(
    """
    <style>
      .stApp { background: #fff9f3; }
      .block-container { max-width: 820px; padding-top: 3rem; }
      h1 { color: #382c34; letter-spacing: -0.04em; }
      [data-testid="stTextArea"] textarea {
        background: #fffdf9; border: 2px solid #eaded3; border-radius: 16px;
        min-height: 145px;
      }
      .stButton > button {
        width: 100%; border: 0; border-radius: 999px; color: white;
        background: #e85f86; font-weight: 700; padding: .75rem 1rem;
      }
      .advice-card {
        background: white; border-radius: 18px; padding: 1.1rem 1.25rem;
        margin: .75rem 0; box-shadow: 0 5px 22px rgba(72, 44, 52, .07);
        border-left: 6px solid var(--accent);
      }
      .advice-card h3 { margin: 0 0 .4rem; color: #382c34; }
      .advice-card p { margin: 0; color: #574b51; line-height: 1.55; }
      .tiny-note { text-align: center; color: #897980; font-size: .82rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("💌 The Loft Line")
st.write(
    "Tell the loft what happened. Five wildly different personalities will "
    "weigh in on your awkward situation."
)

situation = st.text_area(
    "What happened?",
    placeholder=(
        "I waved back at someone who was actually waving at the person behind me, "
        "and now I see them every morning..."
    ),
    max_chars=2000,
)

if st.button("Shake for advice ✨", type="primary"):
    if len(situation.strip()) < 10:
        st.warning("Give the roommates a little more to work with—at least 10 characters.")
    else:
        try:
            with st.spinner("The apartment group chat is typing…"):
                answers = get_claude_advice(situation.strip())
            st.session_state["answers"] = answers
            st.session_state["demo_mode"] = False
        except RuntimeError as exc:
            if str(exc) == "missing_api_key":
                st.session_state["answers"] = get_demo_advice()
                st.session_state["demo_mode"] = True
            else:
                st.error("Something went wrong while gathering advice. Please try again.")
        except (json.JSONDecodeError, ValueError):
            st.error("The advice came back in an unexpected format. Give it another shake.")
        except Exception as exc:
            st.error(f"Claude couldn't answer just now: {exc}")

if "answers" in st.session_state:
    st.subheader("The roommates have thoughts")
    personality_by_name = {person["name"]: person for person in PERSONALITIES}
    for answer in st.session_state["answers"]:
        person = personality_by_name[answer["name"]]
        safe_advice = escape(answer["advice"])
        st.markdown(
            f"""
            <div class="advice-card" style="--accent: {person['color']}">
              <h3>{person['emoji']} {person['name']}</h3>
              <p>{safe_advice}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if st.session_state.get("demo_mode"):
        st.info(
            "You’re seeing built-in sample advice. Add ANTHROPIC_API_KEY to your "
            ".env file for personalized Claude responses."
        )

st.markdown(
    '<p class="tiny-note">Unofficial fan-made project · Not affiliated with or endorsed by New Girl or its rights holders · For entertainment, not professional advice</p>',
    unsafe_allow_html=True,
)
