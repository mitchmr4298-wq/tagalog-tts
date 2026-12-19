import re
import asyncio
import streamlit as st
import edge_tts

st.set_page_config(page_title="Tagalog Edge TTS", page_icon="🎙️")
st.title("🎙️ Tagalog Edge TTS")

def clean_srt(content):
    content = re.sub(r'\d+\r?\n\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}', '', content)
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    return " ".join(lines)

text_input = st.text_area("I-paste ang Script:", height=180, placeholder="I-paste ang imong Tagalog script diri...")
uploaded_file = st.file_uploader("O Mag-upload og .TXT / .SRT File:", type=["txt", "srt"])

voice_choice = st.selectbox("Pilia ang Tingog:", ["Angelo (Lalaki)", "Blessica (Babaye)"])
rate = st.slider("Kapaspason (Speed %):", -50, 50, 0, step=5)
pitch = st.slider("Tono (Pitch Hz):", -20, 20, 0, step=2)

async def generate_audio(text, voice, rate_str, pitch_str, out_file):
    communicate = edge_tts.Communicate(text, voice, rate=rate_str, pitch=pitch_str)
    await communicate.save(out_file)

if st.button("Generate MP3", type="primary", use_container_width=True):
    final_text = ""
    if uploaded_file is not None:
        raw = uploaded_file.read().decode("utf-8", errors="ignore")
        final_text = clean_srt(raw) if uploaded_file.name.lower().endswith(".srt") else raw
    elif text_input.strip():
        final_text = text_input.strip()

    if not final_text:
        st.warning("Pagbutang una og text o pag-upload og file!")
    else:
        with st.spinner("Nag-generate og audio... Palihug huwat."):
            voice_id = "fil-PH-AngeloNeural" if "Angelo" in voice_choice else "fil-PH-BlessicaNeural"
            rate_str = f"{rate:+d}%"
            pitch_str = f"{pitch:+d}Hz"
            output_path = "tagalog_voiceover.mp3"
            
            asyncio.run(generate_audio(final_text, voice_id, rate_str, pitch_str, output_path))
            
            with open(output_path, "rb") as f:
                audio_bytes = f.read()
            
            st.success("Human na!")
            st.audio(audio_bytes, format="audio/mp3")
            st.download_button(
                label="⬇️ Download MP3",
                data=audio_bytes,
                file_name="tagalog_voiceover.mp3",
                mime="audio/mp3",
                use_container_width=True
            )
