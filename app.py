import os, json, zipfile, io
from pathlib import Path
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AI Series Studio", page_icon="🎬", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(145deg,#faf7ff,#fff 55%,#f7f2ff);color:#281846}
.block-container{max-width:1180px;padding-top:2rem}
.hero{padding:42px 28px;border-radius:22px;background:linear-gradient(110deg,#eee4ff,#fff0f7);text-align:center;border:1px solid #e8dcf7}
.hero h1{font-size:42px;color:#542a9a;margin:0;font-weight:850}
.hero p{color:#81738e}
div.stButton>button{background:#7544c8;color:white;border:0;border-radius:10px;font-weight:700}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>✦ AI SERIES STUDIO</h1><p>Create connected stories, recurring characters and episode scripts with AI.</p></div>', unsafe_allow_html=True)
st.write("")
with st.sidebar:
    st.header("Studio settings")
    api_key = st.text_input("Gemini API key", value=st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY","")), type="password")
    model = st.text_input("Gemini model", value="gemini-2.5-flash")
    st.caption("Your API key is used only for your generation requests.")
if "bible" not in st.session_state: st.session_state.bible = None
if "episodes" not in st.session_state: st.session_state.episodes = []
a,b = st.columns([1.1,.9], gap="large")
with a:
    st.subheader("🎬 Build your series")
    title = st.text_input("Series title", "The Lost Kingdom")
    idea = st.text_area("Story idea", "A young historian discovers a hidden kingdom beneath an abandoned desert city. Each clue reveals a secret about her family.", height=120)
    c1,c2 = st.columns(2)
    with c1:
        genre = st.selectbox("Genre", ["Mystery","Fantasy","Horror","Adventure","Historical","Drama","Sci-fi","Action"])
        language = st.selectbox("Language", ["Moroccan Darija","Arabic (Modern Standard)","English","French"])
        count = st.selectbox("Episodes per season", [4,5,6,8,10,12], index=4)
    with c2:
        minutes = st.selectbox("Minutes per episode", [1,3,5,8,10,15], index=2)
        style = st.selectbox("Visual style", ["Cinematic realistic","Anime","3D animation","Documentary"])
    if st.button("✨ CREATE SERIES BIBLE", use_container_width=True):
        if not api_key: st.error("Add your Gemini API key in the sidebar first.")
        else:
            try:
                client = genai.Client(api_key=api_key)
                prompt = f"""Create a detailed series bible as valid JSON only for this show.
Title: {title}. Genre: {genre}. Language: {language}. Episodes: {count}.
Premise: {idea}
Return keys: series_title, logline, world_rules (array), characters (array of objects with name, role, personality, appearance), season_arc (array of {count} objects with episode, title, summary, cliffhanger). Maintain strong continuity."""
                with st.spinner("Building the series world and season arc..."):
                    response = client.models.generate_content(model=model, contents=prompt, config=types.GenerateContentConfig(response_mime_type="application/json"))
                    st.session_state.bible = json.loads(response.text)
                    st.session_state.episodes = []
                    st.session_state.settings = {"title":title,"idea":idea,"genre":genre,"language":language,"count":count,"minutes":minutes,"style":style}
                st.success("Series bible created.")
            except Exception as e: st.error(f"Generation failed: {e}")
with b:
    st.subheader("📊 Production overview")
    if st.session_state.bible:
        bible=st.session_state.bible
        st.metric("Episode scripts", f"{len(st.session_state.episodes)}/{st.session_state.settings['count']}")
        st.progress(len(st.session_state.episodes)/st.session_state.settings["count"])
        st.write("**Logline**")
        st.write(bible.get("logline",""))
        st.write("**Main characters**")
        for ch in bible.get("characters",[]): st.markdown(f"- **{ch.get('name','Character')}** — {ch.get('role','')}")
    else:
        st.info("Create a series bible to unlock episode production.")
if st.session_state.bible:
    st.divider()
    st.subheader("📺 Episode writer")
    bible=st.session_state.bible
    arc=bible.get("season_arc",[])
    done={x["episode"] for x in st.session_state.episodes}
    remaining=[x for x in arc if x.get("episode") not in done]
    if remaining:
        item=remaining[0]
        st.markdown(f"**Next: Episode {item.get('episode')} — {item.get('title','Untitled')}**")
        st.caption(item.get("summary",""))
        if st.button("✍️ GENERATE NEXT EPISODE", use_container_width=True):
            if not api_key: st.error("Add your Gemini API key in the sidebar.")
            else:
                try:
                    client=genai.Client(api_key=api_key)
                    memory="\n".join([f"Episode {x['episode']}: {x['title']}\n{x['script']}" for x in st.session_state.episodes[-2:]])
                    prompt=f"""Write episode {item.get('episode')} of {bible.get('series_title')}.
Series bible: {json.dumps(bible,ensure_ascii=False)}
Episode plan: {json.dumps(item,ensure_ascii=False)}
Previous episode continuity: {memory or 'This is the first episode.'}
Write a compelling {st.session_state.settings['minutes']}-minute episode in {st.session_state.settings['language']}.
Return JSON only with keys title, recap, scenes (array of objects: scene, visual, narration, subtitle). Keep character appearance and story facts consistent."""
                    with st.spinner("Writing the next episode..."):
                        res=client.models.generate_content(model=model,contents=prompt,config=types.GenerateContentConfig(response_mime_type="application/json"))
                        script=json.loads(res.text)
                        st.session_state.episodes.append({"episode":item.get("episode"),"title":script.get("title",item.get("title")),"script":json.dumps(script,ensure_ascii=False,indent=2)})
                    st.rerun()
                except Exception as e: st.error(f"Episode generation failed: {e}")
    else: st.success("All planned episode scripts are ready.")
    for ep in st.session_state.episodes:
        with st.expander(f"Episode {ep['episode']}: {ep['title']}"):
            st.code(ep["script"], language="json")
    payload={"series_bible":bible,"episodes":st.session_state.episodes}
    st.download_button("⬇️ DOWNLOAD SERIES PROJECT (JSON)",json.dumps(payload,ensure_ascii=False,indent=2).encode(),file_name="ai-series-project.json",mime="application/json",use_container_width=True)
st.caption("AI Series Studio · Cloud-powered story development. Video rendering and voice generation can be connected as separate production services.")
