# 💬 Chatbot

A simple Streamlit chat app on top of OpenAI's chat models. Replies stream in as they are written, and the whole conversation is sent with each question, so the bot remembers what was said. Based on Streamlit's [chatbot template](https://github.com/streamlit/chatbot-template).

## Run it on your own machine

1. Install the requirements

   ```
   $ pip install -r requirements.txt
   ```

2. Run the app

   ```
   $ streamlit run streamlit_app.py
   ```

## Settings

The app needs an [OpenAI API key](https://platform.openai.com/account/api-keys). It looks for one in this order:

1. `OPENAI_API_KEY` in `.streamlit/secrets.toml` (copy [`.streamlit/secrets.toml.example`](.streamlit/secrets.toml.example); git ignores the real file). On Streamlit Community Cloud, add it under the app's **Secrets** instead.
2. The `OPENAI_API_KEY` environment variable.
3. Otherwise the app asks for the key in a password box.

The model is `gpt-4o-mini` unless `OPENAI_MODEL` is set in the same places.

If OpenAI rejects a request (wrong key, no credit, no connection), the app shows the reason instead of a traceback, and you can ask again. **Clear chat** in the sidebar starts a new conversation.

## Tests

```
$ pip install pytest
$ pytest
```

The tests use a fake OpenAI client, so they need no key and make no API calls.
