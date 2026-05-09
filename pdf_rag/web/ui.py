UI_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PDF Knowledge Assistant</title>
  <style>
    :root {
      --bg: #f6f7f9;
      --panel: #fff;
      --text: #1f2933;
      --muted: #65717f;
      --line: #d9dee5;
      --accent: #176b87;
      --danger: #b42318;
      --danger-bg: #fff1f0;
      --ok: #13795b;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font: 16px "Segoe UI", Arial, sans-serif;
      letter-spacing: 0;
    }

    .shell {
      width: min(1180px, calc(100% - 32px));
      margin: 0 auto;
      padding: 28px 0;
    }

    header, main {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 360px;
      gap: 18px;
      align-items: start;
    }

    header { margin-bottom: 22px; }

    h1 {
      margin: 0 0 6px;
      font-size: 32px;
      line-height: 1.1;
    }

    h2 {
      margin: 0 0 12px;
      font-size: 19px;
    }

    p {
      margin: 0;
      color: var(--muted);
      line-height: 1.45;
    }

    section, .status {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: 0 14px 35px rgba(31, 41, 51, 0.08);
    }

    .status, section { padding: 16px; }

    .status-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      padding: 4px 0;
      color: var(--muted);
      font-size: 14px;
    }

    .status-row strong {
      color: var(--text);
      text-align: right;
      overflow-wrap: anywhere;
    }

    label {
      display: block;
      margin-bottom: 8px;
      font-weight: 650;
    }

    textarea {
      border: 1px solid var(--line);
      border-radius: 8px;
      font: inherit;
      color: var(--text);
      background: #fff;
    }

    textarea {
      width: 100%;
      min-height: 132px;
      resize: vertical;
      padding: 14px;
      line-height: 1.45;
    }

    textarea:focus {
      outline: 3px solid rgba(23, 107, 135, 0.18);
      border-color: var(--accent);
    }

    .toolbar, .prompt-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }

    .toolbar { margin-top: 12px; }

    .prompt-editor {
      display: none;
      margin-top: 14px;
    }

    .prompt-editor.open { display: block; }

    .prompt-editor textarea {
      min-height: 160px;
      font-size: 14px;
    }

    .prompt-header {
      margin-bottom: 8px;
    }

    .prompt-header label { margin: 0; }

    button {
      border: 1px solid transparent;
      border-radius: 8px;
      padding: 10px 14px;
      font: inherit;
      font-weight: 650;
      cursor: pointer;
    }

    button:disabled {
      cursor: not-allowed;
      opacity: .65;
    }

    .primary {
      background: var(--accent);
      color: #fff;
    }

    .secondary {
      background: #fff;
      border-color: var(--line);
      color: var(--text);
    }

    .danger {
      width: 100%;
      background: var(--danger-bg);
      border-color: #f3b5ae;
      color: var(--danger);
    }

    .answer, .message, .pdf, .source {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fbfcfd;
    }

    .answer {
      margin-top: 18px;
      padding: 16px;
      min-height: 150px;
      white-space: pre-wrap;
      line-height: 1.55;
    }

    .sources, .pdf-list {
      display: grid;
      gap: 10px;
    }

    .sources { margin-top: 14px; }

    .pdf-list {
      display: none;
      max-height: 280px;
      overflow: auto;
      margin: 12px 0 18px;
    }

    .pdf-list.open { display: grid; }

    .source, .pdf {
      padding: 12px;
      overflow-wrap: anywhere;
    }

    .source-title {
      font-weight: 700;
      margin-bottom: 5px;
    }

    .source-meta {
      color: var(--muted);
      font-size: 14px;
      margin-bottom: 8px;
    }

    .notice, .message {
      margin-top: 12px;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.45;
    }

    .message {
      padding: 10px 12px;
      white-space: pre-wrap;
    }

    .message.error {
      color: var(--danger);
      background: var(--danger-bg);
      border-color: #f3b5ae;
    }

    .message.ok {
      color: var(--ok);
      background: #effaf5;
      border-color: #a8dec9;
    }

    .side-actions {
      display: grid;
      gap: 10px;
      margin-top: 14px;
    }

    @media (max-width: 860px) {
      header, main { display: block; }
      .status, .side { margin-top: 16px; }
      h1 { font-size: 27px; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <header>
      <div>
        <h1>PDF Knowledge Assistant</h1>
        <p>Ask questions from the PDFs in the local documents folder.</p>
      </div>
      <div class="status" aria-live="polite">
        <div class="status-row"><span>PDF folder</span><strong id="pdfDir">Loading</strong></div>
        <div class="status-row"><span>PDF files</span><strong id="pdfCount">0</strong></div>
        <div class="status-row"><span>Indexed chunks</span><strong id="pointCount">Unknown</strong></div>
        <div class="status-row"><span>Document language</span><strong id="documentLanguage">Detecting</strong></div>
        <div class="status-row"><span>Storage</span><strong id="storageMode">Local</strong></div>
      </div>
    </header>

    <main>
      <section>
        <label for="question">Question</label>
        <textarea id="question" placeholder="How should cables and wiring systems be marked?"></textarea>
        <div class="toolbar">
          <span class="notice">Sources are selected automatically from the best matches.</span>
          <div>
            <button class="secondary" id="editPromptButton" type="button">Edit prompt</button>
            <button class="primary" id="askButton" type="button">Ask</button>
          </div>
        </div>
        <div class="prompt-editor" id="promptEditor">
          <div class="prompt-header">
            <label for="systemPrompt">System prompt</label>
            <div>
              <button class="secondary" id="savePromptButton" type="button">Save prompt</button>
              <button class="secondary" id="resetPromptButton" type="button">Reset prompt</button>
            </div>
          </div>
          <textarea id="systemPrompt"></textarea>
        </div>
        <div class="answer" id="answer">Your answer will appear here.</div>
        <div class="sources" id="sources"></div>
      </section>

      <section class="side">
        <h2>Documents</h2>
        <p id="documentSummary">Loading documents...</p>
        <div class="side-actions">
          <button class="secondary" id="openDocsButton" type="button">Open docs folder</button>
          <button class="secondary" id="toggleDocumentsButton" type="button">Show document list</button>
          <button class="danger" id="rebuildButton" type="button">Reset and index PDFs</button>
        </div>
        <div class="pdf-list" id="pdfList"></div>
        <div class="notice">Use reset after adding or removing PDF files. The prompt language is selected automatically from the documents.</div>
        <div class="message" id="message">Ready.</div>
      </section>
    </main>
  </div>

  <script>
    const questionEl = document.getElementById("question");
    const systemPromptEl = document.getElementById("systemPrompt");
    const promptEditor = document.getElementById("promptEditor");
    const askButton = document.getElementById("askButton");
    const editPromptButton = document.getElementById("editPromptButton");
    const savePromptButton = document.getElementById("savePromptButton");
    const resetPromptButton = document.getElementById("resetPromptButton");
    const openDocsButton = document.getElementById("openDocsButton");
    const rebuildButton = document.getElementById("rebuildButton");
    const toggleDocumentsButton = document.getElementById("toggleDocumentsButton");
    const answerEl = document.getElementById("answer");
    const sourcesEl = document.getElementById("sources");
    const messageEl = document.getElementById("message");
    const pdfList = document.getElementById("pdfList");
    let languages = {};
    let promptEdited = false;
    let documentLanguage = "en";

    function setMessage(text, kind = "") {
      messageEl.textContent = text;
      messageEl.className = kind ? `message ${kind}` : "message";
    }

    function setBusy(isBusy) {
      askButton.disabled = isBusy;
      rebuildButton.disabled = isBusy;
      savePromptButton.disabled = isBusy;
      resetPromptButton.disabled = isBusy;
      editPromptButton.disabled = isBusy;
      openDocsButton.disabled = isBusy;
      toggleDocumentsButton.disabled = isBusy;
    }

    function updateQuestionPlaceholder() {
      const languageConfig = languages[documentLanguage] || languages.en || {};
      questionEl.placeholder = languageConfig.question_placeholder || "How should cables and wiring systems be marked?";
    }

    async function api(path, options = {}) {
      const response = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options
      });
      const text = await response.text();
      let data = {};
      if (text) {
        try { data = JSON.parse(text); } catch { data = { detail: text }; }
      }
      if (!response.ok) {
        throw new Error(data.detail || `Request failed with status ${response.status}`);
      }
      return data;
    }

    function renderSources(sources) {
      sourcesEl.innerHTML = "";
      for (const source of sources || []) {
        const item = document.createElement("article");
        item.className = "source";
        item.innerHTML = `
          <div class="source-title"></div>
          <div class="source-meta"></div>
        `;
        item.querySelector(".source-title").textContent = source.file_name;
        const score = typeof source.score === "number" ? source.score.toFixed(4) : "n/a";
        const vector = typeof source.vector_score === "number" ? source.vector_score.toFixed(4) : "n/a";
        const keyword = typeof source.keyword_score === "number" ? source.keyword_score.toFixed(4) : "n/a";
        item.querySelector(".source-meta").textContent = `Page ${source.page} · Score ${score} · Vector ${vector} · Keyword ${keyword}`;
        sourcesEl.appendChild(item);
      }
    }

    function renderDocuments(files) {
      pdfList.innerHTML = "";
      const visibleFiles = files.length ? files : ["No PDF files found."];
      for (const file of visibleFiles) {
        const item = document.createElement("div");
        item.className = "pdf";
        item.textContent = file;
        pdfList.appendChild(item);
      }
    }

    async function loadStatus() {
      try {
        const data = await api("/status");
        documentLanguage = data.document_language || "en";
        updateQuestionPlaceholder();
        document.getElementById("pdfDir").textContent = data.pdf_dir;
        document.getElementById("pdfCount").textContent = data.pdf_files.length;
        document.getElementById("pointCount").textContent = data.indexed_chunks ?? "Unknown";
        document.getElementById("storageMode").textContent = data.qdrant_mode;
        document.getElementById("documentLanguage").textContent = data.document_language_name || "English";
        document.getElementById("documentSummary").textContent = `${data.pdf_files.length} PDF file(s) found.`;
        renderDocuments(data.pdf_files);
        await loadPrompts();
      } catch (error) {
        setMessage(error.message, "error");
      }
    }

    async function loadPrompts() {
      try {
        const data = await api("/prompts");
        languages = data.languages || {};
        documentLanguage = data.active?.language || documentLanguage;
        updateQuestionPlaceholder();
        if (!promptEdited) {
          systemPromptEl.value = data.active?.prompt || "";
        }
      } catch (error) {
        setMessage(error.message, "error");
      }
    }

    askButton.addEventListener("click", async () => {
      const question = questionEl.value.trim();
      if (!question) {
        setMessage("Type a question first.", "error");
        questionEl.focus();
        return;
      }

      setBusy(true);
      answerEl.textContent = "Thinking...";
      sourcesEl.innerHTML = "";
      setMessage("Searching the indexed PDFs...");

      try {
        const data = await api("/ask", {
          method: "POST",
          body: JSON.stringify({
            question,
            system_prompt: systemPromptEl.value.trim() || null
          })
        });
        answerEl.textContent = data.answer;
        renderSources(data.sources);
        setMessage(`Answer ready. ${data.sources.length} source(s) returned.`, "ok");
      } catch (error) {
        answerEl.textContent = "Could not answer the question.";
        setMessage(error.message, "error");
      } finally {
        setBusy(false);
      }
    });

    editPromptButton.addEventListener("click", () => {
      const isOpen = promptEditor.classList.toggle("open");
      editPromptButton.textContent = isOpen ? "Hide prompt" : "Edit prompt";
    });

    savePromptButton.addEventListener("click", async () => {
      const prompt = systemPromptEl.value.trim();
      if (!prompt) {
        setMessage("Prompt cannot be empty.", "error");
        return;
      }

      setBusy(true);
      setMessage("Saving prompt...");

      try {
        const data = await api("/prompts", {
          method: "POST",
          body: JSON.stringify({ language: documentLanguage, prompt })
        });
        systemPromptEl.value = data.prompt || prompt;
        promptEdited = false;
        setMessage("Prompt saved.", "ok");
      } catch (error) {
        setMessage(error.message, "error");
      } finally {
        setBusy(false);
      }
    });

    resetPromptButton.addEventListener("click", async () => {
      setBusy(true);
      setMessage("Resetting prompt...");

      try {
        const data = await api(`/prompts/${encodeURIComponent(documentLanguage)}`, { method: "DELETE" });
        systemPromptEl.value = data.prompt || "";
        promptEdited = false;
        setMessage("Prompt reset to default.", "ok");
      } catch (error) {
        setMessage(error.message, "error");
      } finally {
        setBusy(false);
      }
    });

    toggleDocumentsButton.addEventListener("click", () => {
      const isOpen = pdfList.classList.toggle("open");
      toggleDocumentsButton.textContent = isOpen ? "Hide document list" : "Show document list";
    });

    openDocsButton.addEventListener("click", async () => {
      setBusy(true);
      setMessage("Opening docs folder...");

      try {
        await api("/open-docs-folder", { method: "POST", body: "{}" });
        setMessage("Docs folder opened.", "ok");
        await loadStatus();
      } catch (error) {
        setMessage(error.message, "error");
      } finally {
        setBusy(false);
      }
    });

    rebuildButton.addEventListener("click", async () => {
      if (!confirm("Reset the local database and index all PDFs from the folder?")) {
        return;
      }

      setBusy(true);
      setMessage("Rebuilding the index. This can take a few minutes...");

      try {
        const data = await api("/rebuild", { method: "POST", body: "{}" });
        setMessage(`Indexed ${data.indexed_chunks} chunk(s) from ${data.indexed_files} PDF file(s).`, "ok");
        await loadStatus();
      } catch (error) {
        setMessage(error.message, "error");
      } finally {
        setBusy(false);
      }
    });

    questionEl.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
        askButton.click();
      }
    });

    systemPromptEl.addEventListener("input", () => {
      promptEdited = true;
    });

    loadStatus();
  </script>
</body>
</html>
"""
