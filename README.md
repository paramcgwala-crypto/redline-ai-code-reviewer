# Redline: AI Code Reviewer
Git diff ya GitHub PR link do, AI bugs line number aur fix ke saath batata hai. Python 3.10+, Streamlit.

## Local
1. `.env.example` ko `.env` naam se copy karo, API key daalo.
2. `pip install -r requirements.txt`
3. `streamlit run app.py`

## Deploy (Streamlit Community Cloud)
1. Code GitHub repo me push karo (`.env` kabhi nahi).
2. share.streamlit.io pe app banao, main file `app.py`.
3. Advanced settings > Secrets me:
```
GROQ_API_KEY = "your-key"
APP_PASSWORD = "lamba-password"
```
GITHUB_TOKEN tabhi daalo jab PR pe comment chahiye; sirf zaroori repo ki permission do.

## Results (`python eval.py`, 40 API calls; Groq free limits ki wajah se ruk-ruk ke chalega)
| Model | Bugs caught | False alarms |
|---|---|---|
| openai/gpt-oss-120b (Groq) | 30/30 | 4 (abhi verify nahi kiye) |

Test set chhota aur khud banaya hua hai (30 buggy + 10 saaf Python snippets, kuch me hint wale comments), isliye real PR par accuracy kam ho sakti hai.

## Design
- Sirf added lines ki findings rakhi jaati hain.
- Common secrets bhejne se pehle mask hote hain (best effort).
- PR comment sirf button ya `--post` se jata hai.

Private code bina permission AI ko mat bhejo.
