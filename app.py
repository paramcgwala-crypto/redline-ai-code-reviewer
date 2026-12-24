import hmac
import html
import os
import streamlit as st
import reviewer

SAMPLE = """--- a/cart.py
+++ b/cart.py
@@ -0,0 +1,5 @@
+def average_price(items):
+    total = 0
+    for i in range(1, len(items)):
+        total += items[i].price
+    return total / len(items)"""

st.set_page_config(page_title="Redline: AI code reviewer", layout="wide")

# Cloud deploy: keys come from Streamlit secrets and the app stays behind a password
try:
    secrets = dict(st.secrets)
except FileNotFoundError:  # local run, keys come from .env
    secrets = {}
if secrets:
    os.environ.update({k: v for k, v in secrets.items() if isinstance(v, str)})
    password = secrets.get("APP_PASSWORD")
    if not password:
        st.error("Secrets me APP_PASSWORD set karo.")
        st.stop()
    if not hmac.compare_digest(st.text_input("App password", type="password").encode(), password.encode()):
        st.stop()
st.html("""<style>
.block-container{max-width:1200px;padding-top:4.5rem}
.hero{border:1px solid #2b3654;border-radius:14px;padding:24px 28px;background:linear-gradient(120deg,#1b2540,#2a1830)}
.hero h1{margin:0;padding:0;font:700 42px Georgia,serif;text-decoration:underline wavy #ff4d6d 2px;text-underline-offset:10px}
.hero p{margin:16px 0 0;color:#aab4d0}
.code{font:13px/1.8 Consolas,monospace;background:#0e1424;border:1px solid #2b3654;border-radius:10px;overflow-x:auto;padding:8px 0}
.code div{white-space:pre;padding:0 14px}
.add{background:#12301f}.del{background:#3a1a25}.hit{box-shadow:inset 4px 0 #ff4d6d}
.code .note{white-space:normal;margin:6px 14px 10px 56px;padding:10px 14px;border-radius:8px;background:#1d2640;border-left:4px solid;font:14px/1.6 sans-serif}
.high{border-color:#ff4d6d}.medium{border-color:#ffb020}.low{border-color:#4da3ff}
</style>""")
st.html('<div class="hero"><h1>Redline</h1><p>AI aapke code pe laal pen chalata hai: bug, line number aur fix.</p></div>')

with st.sidebar:
    st.header("Code do")
    diff_tab, pr_tab = st.tabs(["Diff paste", "GitHub PR"])
    with diff_tab:
        st.button("Sample diff daalo", on_click=lambda: st.session_state.update(diff=SAMPLE, url=""), width="stretch")
        diff = st.text_area("git diff", key="diff", height=280)
    with pr_tab:
        url = st.text_input("Pull request link", key="url", placeholder="https://github.com/owner/repo/pull/12").strip()
        st.caption("Link bhara ho to diff box ki jagah PR review hoga.")
    ok = st.checkbox("Ye code AI ko bhejne ki mujhe permission hai")
    go = st.button("Review karo", type="primary", disabled=not ok, width="stretch")

if go:
    st.session_state.pop("result", None)
    try:
        with st.spinner("Code padha ja raha hai…"):
            r = reviewer.review_pr(url) if url else reviewer.review(diff)
        st.session_state.result = {**r, "url": url}
    except Exception as e:
        st.error(str(e))

r = st.session_state.get("result")
if not r:
    for col, (title, text) in zip(st.columns(3), [
            ("1. Code do", "git diff paste karo ya PR link daalo."),
            ("2. Permission do", "Sirf wahi code bhejo jiski ijazat ho."),
            ("3. Review padho", "Bug wali line ke neeche wajah aur fix.")]):
        with col.container(border=True):
            st.subheader(title)
            st.write(text)
    st.stop()

found = r["findings"]
levels = [str(h["severity"]).lower() for h in found]
cols = st.columns(4)
cols[0].metric("Total bugs", len(found), border=True)
for col, level in zip(cols[1:], ["high", "medium", "low"]):
    col.metric(level.title(), levels.count(level), border=True)
if not found:
    st.success("Koi bug nahi mila. Phir bhi khud check karo.")
if r["masked"]:
    st.warning(f"{r['masked']} secret AI ko bhejne se pehle chhupaya gaya.")
if r["dropped"]:
    st.caption(f"{r['dropped']} finding galat line pe thi, hata di.")

def card(h):
    level = html.escape(str(h["severity"]).lower())
    text = html.escape(f"{h['why']} Fix: {h['fix']}").replace("\n", " ")
    return f'<div class="note {level}"><b>{level.title()}: {html.escape(str(h["title"]))}</b><br>{text}</div>'

names = []
for f in r["files"]:
    count = sum(h["file"] == f["file"] for h in found)
    names.append(f"{f['file']} ({count})")
for tab, f in zip(st.tabs(names), r["files"]):
    rows = ""
    for num, tag, text in f["lines"]:
        hits = [h for h in found if tag == "+" and h["file"] == f["file"] and h["line"] == num]
        kind = {"+": "add", "-": "del"}.get(tag, "") + (" hit" if hits else "")
        rows += f'<div class="{kind}">{num or "":>4}  {tag} {html.escape(text) or " "}</div>'
        rows += "".join(card(h) for h in hits)
    with tab:
        st.html(f'<div class="code">{rows}</div>')

left, right = st.columns(2)
report = "# Redline review\n\n" + "\n".join(
    f"- **{h['severity']}** `{h['file']}:{h['line']}` {h['title']}: {h['why']} Fix: {h['fix']}" for h in found)
left.download_button("Report download karo", report, "review.md", width="stretch")

if r["url"] and found:
    if right.button("PR pe comments post karo", disabled=r.get("posted", False), width="stretch"):
        try:
            reviewer.post_comments(r["url"], r["findings"], r["sha"])
            r["posted"] = True
            st.success("Comments post ho gaye.")
        except Exception as e:
            st.error(str(e))
