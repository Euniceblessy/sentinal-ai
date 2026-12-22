import os, uuid, requests, streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config(page_title="SENTINAL AI", page_icon="🧠", layout="wide")
st.title("🧠 SENTINAL AI")
st.caption("Your Knowledge. Your Intelligence. · Local-first document assistant")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Knowledge base")
    upload = st.file_uploader("Upload a text-based PDF", type=["pdf"])
    if upload and st.button("Index PDF", use_container_width=True):
        try:
            response = requests.post(f"{API}/documents/upload",
                files={"file": (upload.name, upload.getvalue(), "application/pdf")}, timeout=180)
            response.raise_for_status()
            st.success(f"Indexed {response.json()['filename']} ({response.json()['chunks']} chunks).")
        except Exception as e: st.error(str(e))
    st.divider()
    st.subheader("Indexed documents")
    try:
        docs = requests.get(f"{API}/documents", timeout=10).json()
        for doc in docs:
            st.write(f"📄 {doc['filename']} · {doc['pages']} pages")
            if st.button("Remove", key=f"del_{doc['id']}"):
                requests.delete(f"{API}/documents/{doc['id']}", timeout=20)
                st.rerun()
    except Exception:
        st.info("API is starting or unavailable.")
    st.divider()
    if st.button("New conversation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()
    if st.button("Clear saved conversation", use_container_width=True):
        requests.delete(f"{API}/history/{st.session_state.session_id}", timeout=10)
        st.session_state.messages = []
        st.rerun()

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("sources"):
            with st.expander("Sources"):
                for s in item["sources"]:
                    st.write(f"**{s['filename']} — page {s['page']}**")
                    st.caption(s["excerpt"])

prompt = st.chat_input("Ask a question, or try: calculate 18 * (4 + 2)")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"): st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking locally…"):
            try:
                res = requests.post(f"{API}/chat",
                    json={"session_id": st.session_state.session_id, "message": prompt}, timeout=240)
                res.raise_for_status()
                data = res.json()
                st.markdown(data["answer"])
                st.caption(f"{data['tool_used']} · {data['elapsed_ms']} ms")
                if data["sources"]:
                    with st.expander("Sources"):
                        for s in data["sources"]:
                            st.write(f"**{s['filename']} — page {s['page']}**")
                            st.caption(s["excerpt"])
                st.session_state.messages.append({"role":"assistant","content":data["answer"],"sources":data["sources"]})
            except Exception as e:
                st.error(f"Could not reach SENTINAL AI: {e}")
