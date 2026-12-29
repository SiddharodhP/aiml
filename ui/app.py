"""SmartFind demo front end.  Run from the smartfind folder:  streamlit run ui/app.py
(API must be running on :8000). Theme and fonts: .streamlit/config.toml"""
from __future__ import annotations

import os
from datetime import date, datetime, time

import requests
import streamlit as st

API = os.environ.get("SMARTFIND_API", "http://localhost:8000")
EXAMPLES = ["black wallet with a blue stripe", "white Apple charger", "pink umbrella"]
st.set_page_config(page_title="SmartFind", page_icon=":label:", layout="wide")

# The result tag is the one decorated thing on the page: a punched lost-property tag.
st.html("""<style>
:root { --tag: #FFC531; --ink: #16263A; --muted: #4E5D6D; --line: #CFD8E1; --ok: #14775A; }
.block-container { max-width: 1320px; padding: 2rem 2.5rem 3rem; }
[data-testid="stHeader"] { background: transparent; }

.brand { display: flex; align-items: center; gap: .7rem; margin-bottom: .25rem; }
.brand b { font: 800 1.45rem Gabarito, sans-serif; color: var(--ink); }
.brand span { color: var(--muted); }
.brand i { width: 26px; height: 16px; background: var(--tag); position: relative;
           clip-path: polygon(7px 0, 100% 0, 100% 100%, 7px 100%, 0 50%); }
.brand i::after { content: ""; position: absolute; left: 6px; top: 5.5px; width: 5px; height: 5px;
                  border-radius: 50%; background: #E9EEF3; }

h1.ask, .ask { font: 800 clamp(2.1rem, 3.4vw, 3rem)/1.05 Gabarito, sans-serif; letter-spacing: -.01em;
               color: var(--ink); margin: .6rem 0 .4rem; padding: 0; }
.lede { color: var(--muted); max-width: 42ch; margin: 0; }

/* Form on the left at a fixed width, results take the rest; they stack when the window is narrow. */
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [class*="st-key-panel"]) { flex-wrap: wrap; gap: 2.5rem; }
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [class*="st-key-panel"]) > [data-testid="stColumn"]:first-child {
    flex: 0 1 390px; min-width: min(390px, 100%); }
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [class*="st-key-panel"]) > [data-testid="stColumn"]:last-child {
    flex: 1 1 420px; min-width: min(420px, 100%); }

[data-testid="stForm"] { padding: 0; border: 0; }
.st-key-results { gap: 1.5rem 1rem; padding-top: 12px; }

[class*="st-key-card_"] { background: #fff; border: 1px solid var(--line); border-radius: 10px;
                          padding: 0 .85rem .85rem; gap: .55rem; }
[class*="st-key-card_"] img { aspect-ratio: 1; object-fit: contain; background: #F3F6F9; border-radius: 4px; }
[class*="st-key-card_"] p { margin: 0; line-height: 1.35; }
[class*="st-key-card_"] [data-testid="stMarkdownContainer"], [class*="st-key-card_"] [data-testid="stMarkdown"] { margin-bottom: 0; }
.st-key-card_top { border: 2px solid var(--ink); }

.tag { display: inline-flex; align-items: center; gap: .5rem; margin: -12px 0 0 -2px; height: 30px;
       padding: 0 .8rem 0 1.5rem; font-weight: 700; color: var(--ink); background: #DCE4EC; position: relative;
       clip-path: polygon(11px 0, 100% 0, 100% 100%, 11px 100%, 0 50%); }
.tag::before { content: ""; position: absolute; left: 10px; top: 11px; width: 8px; height: 8px;
               border-radius: 50%; background: #fff; }
.tag.top { background: var(--tag); }
.what { font-weight: 700; }
.where { color: var(--muted); font-size: .92rem; }
.same { color: var(--ok); font-weight: 700; font-size: .92rem; }
.hint { color: var(--muted); }
[class*="st-key-card_"] > :last-child { margin-top: auto; }   /* buttons line up across a row */
.st-key-results { align-items: stretch; }
@media (max-width: 640px) { [class*="st-key-card_"] { width: 100% !important; } }
button:focus-visible { outline: 3px solid #1B4F8F; outline-offset: 2px; }
</style>""")


def call(method: str, path: str, **kw) -> requests.Response | None:
    """Every API call goes through here so a stopped server gives one clear message."""
    try:
        return requests.request(method, f"{API}{path}", timeout=600, **kw)
    except requests.RequestException:
        st.error(f"The SmartFind server is not answering at {API}. Start it with: "
                 "python -m uvicorn api.main:app --port 8000")
        return None


@st.cache_data(ttl=300, show_spinner="Starting SmartFind (first load takes up to a minute)...")
def taxonomy():
    return requests.get(f"{API}/taxonomy", timeout=300).json()


def place(path: str) -> str:
    return ", ".join(reversed(path.split(" > ")))


def nice_time(iso: str) -> str:
    d = datetime.fromisoformat(iso)
    return f"{d.day} {d:%b %Y}, {d:%I:%M %p}".replace(", 0", ", ")


def ask(headline: str, lede: str):
    st.markdown(f'<h1 class="ask">{headline}</h1><p class="lede">{lede}</p>', unsafe_allow_html=True)


def pick_example(text: str):
    st.session_state["lost_text"] = text
    st.session_state["run_search"] = True


@st.dialog("Is this yours?")
def claim_dialog(m: dict):
    fid = m["id"]
    if st.session_state.get("claimed") == fid:
        st.success("Answer matched. Collect your item from the lost-and-found desk.")
        if st.button("Done", type="primary", width="stretch"):
            st.session_state.pop("claimed")
            st.rerun()
        return
    st.image(API + m["image_url"], width=220)
    r = call("GET", f"/claim/{fid}")
    if r is None:
        return
    if not r.ok:
        st.error("This item is no longer available.")
        return
    st.write("Answer this to prove it is yours. You have 3 tries.")
    with st.form("claim_form", border=False):
        answer = st.text_input(r.json()["question"], placeholder="Your answer")
        go = st.form_submit_button("Check my answer", type="primary", width="stretch")
    if go:
        if not answer.strip():
            st.warning("Type an answer first.")
            return
        with st.spinner("Checking your answer..."):
            r = call("POST", f"/claim/{fid}", data={"answer": answer})
        if r is None:
            return
        if r.status_code == 409:
            st.error("This item has already been returned to its owner.")
        elif r.json()["passed"]:
            st.session_state["results"] = [x for x in st.session_state.get("results", []) if x["id"] != fid]
            st.session_state["claimed"] = fid
            st.rerun(scope="fragment")
        elif r.json().get("locked"):
            st.error("3 wrong answers: this item is locked. Ask at the admin office.")
        else:
            st.error("That answer does not match. Check the spelling or try another detail.")


def result_card(i: int, m: dict):
    key = "card_top" if i == 0 else f"card_{m['id']}"
    with st.container(key=key, width=232):
        label = "Closest match" if i == 0 else f"Match {i + 1}"
        st.markdown(f'<div class="tag{" top" if i == 0 else ""}">{label}</div>', unsafe_allow_html=True)
        st.image(API + m["image_url"], width="stretch")
        what = m["category"].split(" > ")[-1]
        info = (f'<p class="what">{what}</p><p class="where">{place(m["location"])}</p>'
                f'<p class="where">Found {nice_time(m["found_at"])}</p>')
        note = m.get("caption") or m.get("note")
        if note:
            st.markdown(info + f'<p class="where">{note}</p>', unsafe_allow_html=True)
        else:
            st.markdown(info, unsafe_allow_html=True)
        if m.get("same_object") is True:
            st.markdown(f'<p class="same">Same object as your photo ({m["inliers"]} points match)</p>',
                        unsafe_allow_html=True)
        if st.button("This is mine", key="claim" + m["id"], width="stretch"):
            claim_dialog(m)


st.html('<div class="brand"><i></i><b>SmartFind</b><span>Campus lost and found</span></div>')
try:
    tx = taxonomy()
except Exception:  # noqa: BLE001
    st.error(f"The SmartFind server is not answering at {API}. Start it with: "
             "python -m uvicorn api.main:app --port 8000, then reload this page.")
    st.stop()

tab_lost, tab_found = st.tabs(["I lost something", "I found something"])

with tab_lost:
    left, right = st.columns(2)
    with left, st.container(key="panel"):
        ask("What did you lose?", "Describe it the way you would to a friend. Colour, brand, stickers "
                                  "and scratches all help.")
        with st.form("search_form", border=False):
            text = st.text_area("Description", key="lost_text", height=110, label_visibility="collapsed",
                                placeholder="black Milton bottle with a NASA sticker")
            with st.expander("Add where, when or a photo"):
                cat = st.selectbox("Category", tx["categories"], index=None, placeholder="Any category")
                loc = st.selectbox("Where you think you lost it", tx["locations"], index=None,
                                   placeholder="Not sure")
                day = st.date_input("Roughly when", value=None, max_value=date.today(), format="DD/MM/YYYY")
                ophoto = st.file_uploader("A photo of the item, if you have one", type=["jpg", "jpeg", "png"],
                                          help="Lets SmartFind check for the exact same object, not just a similar one.")
            go = st.form_submit_button("Find my item", type="primary", width="stretch")
    if go or st.session_state.pop("run_search", False):
        if not text.strip():
            st.session_state.pop("results", None)
            left.warning("Describe the item first.")
        else:
            files = {"photo": (ophoto.name, ophoto.getvalue())} if ophoto is not None else None
            when = datetime.combine(day, time(12, 0)).isoformat(timespec="minutes") if day else None
            with right, st.spinner("Looking through found items..."):
                r = call("POST", "/search", files=files, data={"text": text, "category": cat, "location": loc,
                                                               "lost_at": when, "k": 8})
            if r is not None:
                st.session_state["results"] = r.json() if r.ok else None
                if not r.ok:
                    right.error(f"Search failed: {r.text}")
    res = st.session_state.get("results")
    with right:
        if res is None:
            st.markdown('<p class="hint">Found items that match will show up here, closest first. '
                        'Try one of these:</p>', unsafe_allow_html=True)
            with st.container(horizontal=True):
                for ex in EXAMPLES:
                    st.button(ex, key="ex" + ex, on_click=pick_example, args=(ex,))
        elif not res:
            st.info("No found items have been reported yet. Check again later.")
        else:
            with st.container(key="results", horizontal=True):
                for i, m in enumerate(res):
                    result_card(i, m)

with tab_found:
    v = st.session_state.setdefault("found_form", 0)   # bumping this empties the form after a save
    left, right = st.columns(2)
    with left, st.container(key="panel_found"):
        ask("What did you find?", "Add a photo and where you found it. The owner can then find it by describing it.")
        with st.form(f"found_form{v}", border=False):
            photo = st.file_uploader("Photo of the item", type=["jpg", "jpeg", "png", "webp"])
            floc = st.selectbox("Where you found it", tx["locations"], index=None, placeholder="Choose a place")
            c1, c2 = st.columns(2)
            fday = c1.date_input("Found on", max_value=date.today(), format="DD/MM/YYYY")
            ftime = c2.time_input("Time", value=time(12, 0))
            note = st.text_input("Short note (optional)", placeholder="left on a bench near the entrance")
            st.markdown("**Owner check**")
            st.caption("Ask about something the photo does not show, like a scratch on the back or a name "
                       "written inside. Leave it blank and the AI will try to write a question.")
            hq = st.text_input("Question", placeholder="What is written on the sticker?")
            ha = st.text_input("Answer", type="password")
            priv = st.file_uploader("Close-up of that detail (optional, never shown)", type=["jpg", "jpeg", "png"])
            save = st.form_submit_button("Save found item", type="primary", width="stretch")
    if save:
        if photo is None or floc is None:
            left.warning("Add a photo and choose where you found it.")
        else:
            files = {"photo": (photo.name, photo.getvalue())}
            if priv is not None:
                files["private_photo"] = (priv.name, priv.getvalue())
            with left, st.spinner("Saving and reading the photo. This can take about 20 seconds..."):
                r = call("POST", "/found", files=files, data={
                    "location": floc, "found_at": datetime.combine(fday, ftime).isoformat(timespec="minutes"),
                    "note": note, "hidden_question": hq, "hidden_answer": ha})
            if r is not None and r.ok:
                st.session_state["saved"] = r.json()
                st.session_state["found_form"] = v + 1
                st.rerun()
            elif r is not None:
                right.error(f"Could not save the item: {r.text}")
    j = st.session_state.get("saved")
    with right:
        if j is None:
            st.markdown('<p class="hint">Your saved item will show up here, with the category the AI picked.</p>',
                        unsafe_allow_html=True)
        else:
            st.success(f"Saved as {j['id']}. Thanks for handing it in.")
            st.image(f"{API}/image/{j['id']}", caption="The photo people will see", width=300)
            st.markdown(f"**Category the AI picked:** {j['predicted_category'].split(' > ')[-1]}")
            if j.get("caption"):
                st.markdown(f"**What the AI sees:** {j['caption']}")
            if not j.get("has_owner_question"):
                st.warning("This item has no owner check, so anyone could claim it. The AI could not "
                           "write a question from this photo.")
            if j.get("possible_duplicates"):
                ids = ", ".join(d[0] for d in j["possible_duplicates"])
                st.warning(f"This looks like an item already reported: {ids}.")
