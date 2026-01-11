Local run instructions

1. Create and activate a Python virtual environment (optional but recommended):

   python -m venv .venv
   .\.venv\Scripts\activate

2. Install dependencies:

   pip install -r requirements.txt

3. Start the FastAPI server:

   uvicorn api_main:app --reload

4. Open the web UI:

   - Preferred: Open the served UI at `http://127.0.0.1:8000/web/index.html` (the FastAPI server serves the files under `/web`).
   - Alternative: Open the file `web_chat/index.html` in your browser (double-click the file or use your editor's "Open in Browser").
   - The UI sends requests to `http://localhost:8000/chat` by default (or `window.__AUTOSTREAM_API__` if configured in the page).
Quick test with curl (after server is running):

   curl -X POST "http://127.0.0.1:8000/chat" -H "Content-Type: application/json" -d "{\"message\": \"Hi, I'd like to know pricing\"}"

You should receive JSON with `agent_message`, `conversation_state`, and `conversation_id`.

Run the UI with the convenience script (recommended)

- A small launcher script `run_ui.py` is included to automate common local-dev steps:
  - Creates a venv at `.venv` if missing
  - Installs dependencies from `requirements.txt` into the venv
  - Starts the FastAPI backend (`uvicorn api_main:app --reload`) using the venv's Python
  - Waits until the `/chat` endpoint responds, then opens the `web_chat/index.html` file in your browser

Usage:

- From the project root run:

  python run_ui.py

Notes about the script:
- The script invokes the `.venv` python directly and does not "activate" it in your current shell. To interact with the venv manually you can still `source .venv/bin/activate` (mac/linux) or `.\.venv\Scripts\activate` (Windows).
- The script will print a helpful completion message and a `curl` quick-test command once the backend is ready.

Notes
- The server uses an in-memory session store, so conversations are ephemeral and lost when the server restarts.
- CORS is permissive for local development (allow_origins=["*"]). Tighten this for production.
- If you run the backend on a different host/port, set `window.__AUTOSTREAM_API__` in `web_chat/script.js` or update the `API_URL` constant there.
