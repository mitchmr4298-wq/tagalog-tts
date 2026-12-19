import re
import asyncio
import streamlit as st
import edge_tts

st.set_page_config(page_title="Tagalog Podcast TTS", page_icon="🎙️")
st.title("🎙️ Tagalog Podcast & Storytelling TTS")

st.caption("Recommended para sa lalom nga podcast vibe: Angelo | Speed: -10% | Pitch: -8Hz")

def clean_srt(content):
    content = re.sub(r'\d+\r?\n\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}', '', content)
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    return " ".join(lines)

text_input = st.text_area("I-paste ang Script (Pwede naay Emotion & Pause Tags):", height=220)
uploaded_file = st.file_uploader("O Mag-upload og .TXT / .SRT File:", type=["txt", "srt"])

col1, col2 = st.columns(2)
with col1:
    default_voice = st.selectbox("Pilia ang Tingog:", ["Angelo (Lalaki)", "Blessica (Babaye)"])
with col2:
    filename_input = st.text_input("Ngalan sa MP3 File:", value="tagalog_podcast")

base_rate = st.slider("Base Speed (%):", -30, 30, -10, step=5)
base_pitch = st.slider("Base Pitch (Hz):", -20, 15, -8, step=2)

# Subtle ug natural nga adjustments (dili OA ang tingog)
EMOTIONS = {
    "normal":     {"rate": 0,  "pitch": 0,  "vol": "+0%"},
    "curious":    {"rate": 2,  "pitch": 3,  "vol": "+2%"},
    "thoughtful": {"rate": -5, "pitch": -2, "vol": "-3%"},
    "serious":    {"rate": -4, "pitch": -4, "vol": "+5%"},
    "softly":     {"rate": -8, "pitch": -3, "vol": "-15%"},
    "warmly":     {"rate": -2, "pitch": 1,  "vol": "+0%"},
    "galit":      {"rate": 6,  "pitch": 4,  "vol": "+12%"},
    "gulat":      {"rate": 8,  "pitch": 6,  "vol": "+10%"},
}

def make_silence_mp3(duration_sec):
    frame = b'\xff\xf3\x44\xc4' + b'\x00' * 140
    frames_needed = max(1, int(duration_sec / 0.024))
    return frame * frames_needed

def parse_script(raw_text, start_voice):
    pattern = r'(\[(?:normal|curious|thoughtful|serious|softly|warmly|galit|gulat|short pause|long pause|angelo|blessica)\])'
    tokens = re.split(pattern, raw_text, flags=re.IGNORECASE)
    actions = []
    curr_voice = start_voice
    curr_emo = "normal"
    
    for tok in tokens:
        if not tok or not tok.strip():
            continue
        low = tok.strip().lower()
        if low == "[angelo]":
            curr_voice = "fil-PH-AngeloNeural"
        elif low == "[blessica]":
            curr_voice = "fil-PH-BlessicaNeural"
        elif low == "[short pause]":
            actions.append(("pause", 0.35))
        elif low == "[long pause]":
            actions.append(("pause", 0.85))
        elif low.strip("[]") in EMOTIONS:
            curr_emo = low.strip("[]")
        else:
            clean_txt = re.sub(r'\[.*?\]', '', tok).strip()
            if clean_txt:
                actions.append(("speak", curr_voice, curr_emo, clean_txt))
    return actions

async def build_audio(actions, b_rate, b_pitch, out_file):
    with open(out_file, "wb") as final_f:
        for act in actions:
            if act[0] == "pause":
                final_f.write(make_silence_mp3(act[1]))
            else:
                _, voice, emo, txt = act
                mod = EMOTIONS[emo]
                r_str = f"{b_rate + mod['rate']:+d}%"
                p_str = f"{b_pitch + mod['pitch']:+d}Hz"
                v_str = mod["vol"]
                
                comm = edge_tts.Communicate(txt, voice, rate=r_str, pitch=p_str, volume=v_str)
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        final_f.write(chunk["data"])

if st.button("🎙️ Generate Podcast MP3", type="primary", use_container_width=True):
    final_text = ""
    if uploaded_file is not None:
        raw = uploaded_file.read().decode("utf-8", errors="ignore")
        final_text = clean_srt(raw) if uploaded_file.name.lower().endswith(".srt") else raw
    elif text_input.strip():
        final_text = text_input.strip()

    if not final_text:
        st.warning("Pagbutang una og script!")
    else:
        with st.spinner("Nag-render og Tagalog voiceover... Palihug huwat."):
            start_v = "fil-PH-AngeloNeural" if "Angelo" in default_voice else "fil-PH-BlessicaNeural"
            actions = parse_script(final_text, start_v)
            clean_name = re.sub(r'[^a-zA-Z0-9_-]', '_', filename_input.strip() or "voiceover") + ".mp3"
            
            asyncio.run(build_audio(actions, base_rate, base_pitch, clean_name))
            
            with open(clean_name, "rb") as f:
                audio_bytes = f.read()
                
            st.success("Human na!")
            st.audio(audio_bytes, format="audio/mp3")
            st.download_button(
                label=f"⬇️ Download {clean_name}",
                data=audio_bytes,
                file_name=clean_name,
                mime="audio/mp3",
                use_container_width=True
            )
