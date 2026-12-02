# PipingMentor AI: setup and start-up guide (AI edition 0.7.0)

This is your approved application, `PipingMentor_AI (2).html`, with three paused features switched on:

- AI Assistant
- Summary Comparison (the AI Self-Check on the Summaries tab)
- AI Quiz (the Notebook Studio on the Quizzes tab)

Everything else is unchanged: tabs, layout, the Trainer, Trainee and MASEL modules, roadmap, documents, assignments, summary review, local storage and backup. The Drawings analyser was not part of this upgrade and stays paused.

## 1. What is in the folder

| Item | Purpose |
|---|---|
| `PipingMentor_AI.html` | The application. Open it exactly as before. |
| `Start PipingMentor AI.bat` | Starts the local AI server and opens the application. |
| `ai_config.env` | AI settings: provider, model and API key. Stays on your computer. |
| `server/pipingmentor_ai_server.py` | The local AI server (Python standard library only, nothing to install). |
| `vendor/` | Bundled readers for PDF, Word (.docx) and Excel files. Keep this folder next to the HTML file. |

## 2. One-time setup (Windows)

1. **Install Python 3.8 or later** from python.org/downloads, if it is not installed already. During installation, tick **"Add python.exe to PATH"**.
2. **Copy the whole `PipingMentor_AI` folder** to its final place, for example `D:\MASEL\PipingMentor_AI`.
3. **Get an Anthropic API key.** Open console.anthropic.com, go to API keys and create a key.
4. **Open `ai_config.env` in Notepad**, put your key after `ANTHROPIC_API_KEY=`, choose the model, then save:
   ```
   AI_PROVIDER=anthropic
   AI_MODEL=claude-sonnet-5-5
   ANTHROPIC_API_KEY=sk-ant-...your key...
   AI_VISION=true
   ```
   - `claude-sonnet-5-5` is a good balance of quality and cost.
   - `claude-opus-5-5` gives the strongest reasoning at a higher cost.
   - You can change the model at any time; nothing in the HTML is tied to it.

## 3. Daily start-up

1. Double-click **`Start PipingMentor AI.bat`**.
   - A black window opens and shows `Status: READY`. Keep this window open while you use the AI features.
   - The application opens in your browser.
2. When you finish, close the black window.

All non-AI features still work without the server. The AI tabs show a clear message if the server is not running.

**Keep your existing data.** The browser stores your data for the way the file is opened. If you used to double-click the HTML file, keep doing that (the .bat file does exactly this), and all existing accounts, documents, assignments and summaries stay visible. Do not switch to opening the app through `http://localhost:8765`. That address is a different browser storage area, so your existing data would not appear there.

To check the connection: open the MASEL module, then **System**. It shows the AI server address, the provider, the model and whether image reading is available.

## 4. How the three features work

All three features share one document-grounded knowledge system (RAG).

1. **Reading.** When a Trainer uploads a document, it is read page by page:
   - **PDF:** real page numbers. Headings are detected from font size and numbering.
   - **Word (.docx):** the page breaks Word stored in the file. If the file has none, pages are marked "approx."
   - **Excel and CSV:** one page per sheet or block of rows.
   - **Text files:** approximate pages.
   - **Images:** read with the AI model.
   - **Scanned pages and drawings:** a PDF page with almost no text, or with embedded pictures, is rendered as an image and read by the AI model's image analysis. This covers text, tables, callouts, dimensions and a description of the drawing. Pictures inside Word files are read the same way.
   - **Re-index:** if the server was off during upload, these pages are read automatically the next time the document is used with the server running. The Trainer's **Re-index** button does it immediately.
2. **Indexing.** Text is split into sections that never cross a page boundary. Each section keeps its document name, page number and heading. The index is stored in the browser next to the uploaded file.
3. **Retrieving.** For each question, quiz or evaluation, only the documents the user selected are searched. The most relevant sections are sent to the model as numbered sources.
4. **Checking references.** The model cites sources by number only. The application converts those numbers back to the stored document, page and section, so the model cannot invent a page number. Citations to sources that do not exist are removed. Answer lines that relied only on such citations are dropped.

| Feature | What happens |
|---|---|
| **AI Assistant** | Choose the documents for a chat, then ask. The answer explains the concept with headings and steps. Every point carries a citation [1], [2]. Below the answer: *Supporting information* (document › section, page, the specific supporting statement and the source text) and the *Reference box*. Conflicting values between documents get a conflict card that cites both. If the documents do not cover the question, the answer says: "The selected document(s) do not contain sufficient information to answer this question reliably." |
| **Summary Comparison** | Select the reference document and click **AI Self-Check**. The private check gives a score out of 10, correctly covered points, missing important points, technical inaccuracies, recommendations and overall feedback, all with page and section references. When the summary is submitted, the evaluation is attached so the Trainer sees it in the Review queue. The Trainer still gives the final score. |
| **AI Quiz** | Select sources, then **+ New Quiz**. Settings: 5, 10 or 20 questions; Easy, Medium, Hard or Mixed; Multiple choice, True/False, Short answer, Multiple select, Fill in the blank or Mixed types; optional topic. Each question must quote the source page it comes from; quotes that are not found on that page are rejected. A second AI pass checks every answer key against the cited pages and drops doubtful questions. If not enough reliable questions exist, the quiz says so instead of padding. While answering, you can submit each question for instant feedback, use **Explain** (a source-grounded explanation with pages), move freely with the numbered navigator (○ unanswered, • answered, ✓/✗ checked) and **Report question**. Results show the score, correct and incorrect counts, the percentage, the correct answer, the explanation and the source page for every question. Short answers are graded by technical meaning. |

## 5. Using a different or local AI model

The server supports any OpenAI-compatible service, including local models.

**Ollama on the same computer:**
```
AI_PROVIDER=openai_compatible
AI_BASE_URL=http://localhost:11434/v1
AI_MODEL=llama3.1:70b
AI_API_KEY=
AI_VISION=false
```
Set `AI_VISION=true` only if the model can read images. Quality depends heavily on the model; small local models follow the strict JSON and citation rules less reliably.

**Another port or computer:** change `PORT` in `ai_config.env`. Then, in the app, go to **MASEL → System → Change AI server address**.

## 6. Security notes

- The API key lives only in `ai_config.env` and is used only by the local server. It is never in the HTML or sent to the browser.
- The server refuses to serve `ai_config.env` or its own code.
- The server listens on this computer only (127.0.0.1). It is not reachable from the network.
- Document extracts are sent to the configured AI provider when the AI features are used. Use a provider your company has approved for its documents.
- As before, this local edition has no secure multi-user sign-in.

## 7. Troubleshooting

| Message | Fix |
|---|---|
| "The AI server is not running" | Start `Start PipingMentor AI.bat` and keep the window open. |
| "Python 3 was not found" | Install Python and tick "Add python.exe to PATH". |
| "running but not configured" | Fill in `AI_MODEL` and the key in `ai_config.env`, then restart the server. |
| "AI service returned HTTP 401" | The API key is wrong. |
| "AI service returned HTTP 404 … model" | The model name is wrong. |
| "The document reader … was not found" | Keep the `vendor` folder next to the HTML file. |
| A document shows "partly read" | Its scanned pages wait for the AI server. Start the server, then click **Re-index** or simply use the document. |
| "approx. p." in references | The Word file has no stored page breaks. Save it as PDF for exact pages. |
