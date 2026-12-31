# AI Series Studio

A cloud-ready Streamlit application for developing connected AI series.

## Deploy on Streamlit Community Cloud
1. Create a new app at https://share.streamlit.io/
2. Select this repository and the `main` branch.
3. Set the main file path to `app.py`.
4. In Advanced settings / Secrets, add:
   `GEMINI_API_KEY = "your-key"`
5. Deploy.

Get a Gemini key at https://aistudio.google.com/apikey

The app creates a series bible and sequential episode scripts using Gemini. Export the project as JSON. This hosted starter does not render final MP4 videos; video, voice and image generation require additional cloud services and credentials.
