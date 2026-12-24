# Redline: AI Code Reviewer

Git diff ya GitHub pull request ka link do, AI bugs ko line number, wajah aur fix ke saath batata hai.

**Live demo:** https://redline-code-reviewer.streamlit.app (password protected)

## Features

- Diff paste karke ya GitHub PR link se review
- Bug wali line ke neeche note, High / Medium / Low count ke saath
- Review ko Markdown report me download
- PR pe comments post karne ka option (button ya `--post`)

## Tech stack

Python 3.10+, Streamlit, Groq API (`openai/gpt-oss-120b`), GitHub REST API

## Local setup

1. `.env.example` ko `.env` naam se copy karo aur `GROQ_API_KEY` daalo.
2. `pip install -r requirements.txt`
3. `python -m streamlit run app.py`

Terminal se: `python reviewer.py changes.diff` ya `python reviewer.py <PR-link> --post`

## Deploy (Streamlit Community Cloud)

Main file `app.py` rakho aur Advanced settings > Secrets me ye daalo:

```toml
GROQ_API_KEY = "your-key"
APP_PASSWORD = "long-password"
```

`GITHUB_TOKEN` tabhi daalo jab PR pe comment chahiye, aur sirf zaroori repo ki permission do.

## Results

`python eval.py` 30 planted bugs aur 10 saaf snippets check karta hai.

| Run | Bugs caught | False alarms                              |
| --- | ----------- | ----------------------------------------- |
| 1   | 30/30       | 4 (verify nahi kiye)                      |
| 2   | 30/30       | 1 (saaf snippets me; buggy snippets pe 0) |

Run 2 ka saaf wala hissa network error ke baad alag se chalaya gaya. AI ke jawab har run me badal sakte hain.

Test set chhota aur khud banaya hua hai (kuch snippets me hint wale comments hain), isliye real PR par accuracy kam ho sakti hai.

## Design

- Sirf added lines ki findings rakhi jaati hain, taaki galat line number na aaye.
- Common secrets AI ko bhejne se pehle mask hote hain (best effort, guarantee nahi).
- PR comment apne aap nahi jata; button ya `--post` se hi jata hai.

## Limitations

- Groq free plan ki wajah se bade diff reject hote hain.
- Ye human review ki jagah nahi leta.

Private code bina permission AI ko mat bhejo.
