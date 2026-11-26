import streamlit as st
import edge_tts
import asyncio
import tempfile
import os

st.set_page_config(page_title="Astro Voice - Malayalam AI", page_icon="🎙️")

st.title("🎙️ എന്റെ മലയാളം AI വോയ്‌സ് ഓവർ ആപ്പ്")

VOICES = {
    "Midhun (Male - മലയാളം)": "ml-IN-MidhunNeural",
    "Sobhana (Female - മലയാളം)": "ml-IN-SobhanaNeural"
}

uploaded_file = st.file_uploader("സ്ക്രിപ്റ്റ് ഫയൽ (.txt) അപ്‌ലോഡ് ചെയ്യുക (Optional)", type=["txt"])

default_text = ""
if uploaded_file is not None:
    default_text = uploaded_file.read().decode("utf-8", errors="ignore")

text_input = st.text_area(
    "സ്ക്രിപ്റ്റ് ഇവിടെ പേസ്റ്റ് ചെയ്യുക:",
    value=default_text,
    height=200,
    placeholder="മലയാളം ടെക്സ്റ്റ് ഇവിടെ ടൈപ്പ് ചെയ്യുക..."
)

col1, col2, col3 = st.columns(3)
with col1:
    voice_name = st.selectbox("ശബ്ദം തിരഞ്ഞെടുക്കുക", list(VOICES.keys()))
with col2:
    rate = st.slider("വേഗത (Speed %)", -50, 50, -5, step=5)
with col3:
    pitch = st.slider("ഗാംഭീര്യം (Pitch Hz)", -20, 20, -4, step=2)

async def generate_audio(text, voice, rate_str, pitch_str, output_path):
    communicate = edge_tts.Communicate(text, voice, rate=rate_str, pitch=pitch_str)
    await communicate.save(output_path)

if st.button("ഓഡിയോ ഉണ്ടാക്കുക (Generate)", type="primary", use_container_width=True):
    if not text_input.strip():
        st.warning("ദയവായി മലയാളം സ്ക്രിപ്റ്റ് നൽകുക!")
    else:
        with st.spinner("ഓഡിയോ തയ്യാറാക്കുന്നു... കാത്തിരിക്കുക..."):
            voice = VOICES[voice_name]
            rate_str = f"{rate:+d}%"
            pitch_str = f"{pitch:+d}Hz"
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
                output_path = tmp_file.name
            
            asyncio.run(generate_audio(text_input, voice, rate_str, pitch_str, output_path))
            
            with open(output_path, "rb") as audio_file:
                audio_bytes = audio_file.read()
            
            st.success("ഓഡിയോ റെഡിയായി!")
            st.audio(audio_bytes, format="audio/mp3")
            st.download_button(
                label="📥 MP3 ഡൗൺലോഡ് ചെയ്യുക",
                data=audio_bytes,
                file_name="astro_voiceover.mp3",
                mime="audio/mp3",
                use_container_width=True
            )
            os.remove(output_path)
