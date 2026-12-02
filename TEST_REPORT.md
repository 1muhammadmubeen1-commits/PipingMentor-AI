# PipingMentor AI 0.7.0: tests performed

## How it was tested

The upgraded HTML was opened from disk (`file://`, the same way you use it) in Chromium and driven automatically through every tab of the three modules. The real local AI server (`server/pipingmentor_ai_server.py`) was running.

**Important limit:** no Anthropic API key was available in the build environment. The server was therefore pointed at a stand-in AI service that speaks the Anthropic API format.

- The stand-in returns answers built from the sources it receives.
- It also deliberately returns bad output, to prove the application rejects it:
  - a fabricated quote
  - a citation to a source that does not exist
  - a question with a wrong answer key
  - an invented citation inside an answer

These tests prove the whole pipeline: reading, page numbers, retrieval, document isolation, validation, citations, conflict handling, grading, storage and display. They do **not** measure the quality of real model answers. Before trainee use, please run the acceptance checklist at the end with your own key and your own MASEL documents.

Test documents:
- "Piping Around Pumps.pdf": 4 pages, with numbered sections; page 4 is a scanned image with a drawing.
- "Pump Layout Company Standard.pdf": deliberately conflicts on the suction straight run (10 D against 5 D).
- "Valve Selection Guide.docx": a page break and a table.

## Results

| Area | Test | Result |
|---|---|---|
| Upgrade safety | Existing local data from the non-AI edition (accounts, assignments, reviewed summary, roadmap ticks) loaded with the new file | Pass: all records kept, none reset |
| Document reading | PDF page numbers and section headings (2.1, 2.2, 2.3, 3.1 …) | Pass: true page order, correct section per chunk |
| | Scanned PDF page (p. 4) read with AI image analysis | Pass: shown as "AI image reading", searchable, cited as p. 4 |
| | DOCX with a page break and a table | Pass: 2 real pages; table rows kept |
| Assistant | Question answered directly by the document (eccentric reducers) | Pass: cites "2.2 Eccentric reducers, p. 2" |
| | Question needing several sections (straight run, strainer, check valve) | Pass: cites 2.1 and 2.3 (p. 2) and 3.1 (p. 3) |
| | Question about the scanned page (nozzle loads) | Pass: cites "4 Pump Nozzle Loads, p. 4" |
| | Question not covered (LNG tank design pressure) | Pass: "The selected document(s) do not contain sufficient information…", no invented answer |
| | Two documents with conflicting values | Pass: conflict card lists 5 D (Piping Around Pumps, 2.1, p. 2) and 10 D (Company Standard, Section 5, p. 1) |
| | Document isolation: only the Company Standard selected, question on eccentric reducers | Pass: not answered from the other document |
| | Invented citation [S99] in model output | Pass: removed, together with the claim that relied on it |
| AI Quiz | 5 questions, medium, MCQ + True/False, one document | Pass: 5 questions, each with document, section and page |
| | 10 questions, hard, short answer + fill-in, topic "eccentric reducers" | Pass: only the 2 questions the small section supports, with the message "Only 2 of 10 questions could be generated reliably" |
| | 20 questions, mixed difficulty, mixed types, two documents | Pass: questions from both documents; shortfall reported honestly (19 of 20) |
| | Topic absent from the document ("cryogenic storage tanks") | Pass: clear message, no unrelated questions |
| | Fabricated quote, unknown source id, wrong answer key | Pass: all rejected before the quiz was shown |
| | Per-question submit, rationale per option, Explain with pages, navigator, skipping, warning about unanswered questions, final results with correct answer and source | Pass |
| | Short-answer and fill-in grading by meaning | Pass (AI grading call; keyword fallback if the server stops) |
| | Results feed My plan (quizzes taken, average), knowledge gaps, trainer Assessments ("View questions") | Pass |
| Summary Comparison | Complete and accurate summary | Pass: high coverage, page references |
| | Summary with technical mistakes (reducer flat side down, check valve on the suction) | Pass: both listed under Technical inaccuracies with the correct statement and page; score reduced |
| | Very short summary (4 words) | Pass: evaluated, score 0, missing points listed with pages |
| | Submit with reference document | Pass: evaluation stored with the summary, shown to trainee and in the trainer Review queue; trainer review unchanged |
| Existing features | All tabs of Trainee, Trainer and MASEL; assignment creation; roadmap; trainees and trainers lists; audit; backup download | Pass: no page errors |
| Server | Serves the bundled readers; refuses `ai_config.env` and its own code; CORS for the file-opened app | Pass |

## Acceptance checklist with your real key (about 20 minutes)

1. Start the server and confirm that MASEL → System shows "ready".
2. As Trainer, upload two real MASEL training PDFs (one of them scanned, if you have one). Publish them and assign them to all trainees. Confirm the page counts and that no document shows "partly read".
3. As Trainee, ask the Assistant:
   - a question with a known page;
   - a question spanning several sections;
   - a question not in the document.

   Open the cited pages in the PDF and confirm each citation.
4. Generate a 10-question quiz. Pick 3 questions and check their cited pages.
5. Self-check one good summary and one summary with a deliberate error.
