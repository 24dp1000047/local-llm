// Qwen3 4B Scientific Visual Glass UI

const state = {
  chats: [],
  activeChatId: null,
  isStreaming: false,
  abortController: null,
  pendingImages: [],
  thumbCache: new Map(),
  settings: {
    provider: localStorage.getItem("qwen_provider") || "ollama",
    baseUrl: localStorage.getItem("qwen_base_url") || "http://localhost:11434",
    model: localStorage.getItem("qwen_model") || "qwen3:4b",
    temperature: parseFloat(localStorage.getItem("qwen_temp") || "0.6"),
  },
};

// DOM Elements
const sidebar = document.getElementById("sidebar");
const toggleSidebarBtn = document.getElementById("toggleSidebarBtn");
const closeSidebarBtn = document.getElementById("closeSidebarBtn");
const newChatBtn = document.getElementById("newChatBtn");
const chatHistoryList = document.getElementById("chatHistoryList");
const emptyState = document.getElementById("emptyState");
const messagesContainer = document.getElementById("messagesContainer");
const chatScroll = document.getElementById("chatScroll");
const scrollBottomBtn = document.getElementById("scrollBottomBtn");
const promptInput = document.getElementById("promptInput");
const sendBtn = document.getElementById("sendBtn");
const sendIcon = document.getElementById("sendIcon");
const stopIcon = document.getElementById("stopIcon");
const attachBtn = document.getElementById("attachBtn");
const imageInput = document.getElementById("imageInput");
const imagePreviewBar = document.getElementById("imagePreviewBar");
const micBtn = document.getElementById("micBtn");
const scientificToggle = document.getElementById("scientificToggle");
const thinkingToggle = document.getElementById("thinkingToggle");

// Status & Settings DOM
const modelPill = document.getElementById("modelPill");
const statusDot = document.getElementById("statusDot");
const modelLabel = document.getElementById("modelLabel");
const providerBadge = document.getElementById("providerBadge");
const connectionBanner = document.getElementById("connectionBanner");
const enableDemoBtn = document.getElementById("enableDemoBtn");

const settingsModal = document.getElementById("settingsModal");
const openSettingsBtn = document.getElementById("openSettingsBtn");
const closeSettingsBtn = document.getElementById("closeSettingsBtn");
const providerSelect = document.getElementById("providerSelect");
const baseUrlInput = document.getElementById("baseUrlInput");
const modelNameInput = document.getElementById("modelNameInput");
const tempSlider = document.getElementById("tempSlider");
const tempValue = document.getElementById("tempValue");
const detectedModels = document.getElementById("detectedModels");
const testSaveBtn = document.getElementById("testSaveBtn");
const lightboxModal = document.getElementById("lightboxModal");
const closeLightboxBtn = document.getElementById("closeLightboxBtn");
const lightboxContent = document.getElementById("lightboxContent");
const lightboxCaption = document.getElementById("lightboxCaption");

function openLightbox(html, caption = "") {
  lightboxContent.innerHTML = html;
  lightboxCaption.textContent = caption;
  lightboxModal.classList.remove("hidden");
}
closeLightboxBtn.onclick = () => lightboxModal.classList.add("hidden");
lightboxModal.onclick = (e) => {
  if (e.target === lightboxModal) lightboxModal.classList.add("hidden");
};

// Initialize Mermaid
if (window.mermaid) {
  mermaid.initialize({
    startOnLoad: false,
    theme: "dark",
    themeVariables: {
      darkMode: true,
      background: "transparent",
      primaryColor: "#1e293b",
      primaryTextColor: "#f8fafc",
      lineColor: "#38bdf8",
    },
  });
}

// ---------- Initialization ----------
async function init() {
  loadSettingsToModal();
  await loadChats();
  await checkStatus();
  updateSendButton();
}

function loadSettingsToModal() {
  providerSelect.value = state.settings.provider;
  baseUrlInput.value = state.settings.baseUrl;
  modelNameInput.value = state.settings.model;
  tempSlider.value = state.settings.temperature;
  tempValue.textContent = state.settings.temperature;
  updateHeaderPill();
}

function updateHeaderPill() {
  modelLabel.textContent = state.settings.provider === "demo" ? "Qwen3 4B (Demo)" : state.settings.model;
  providerBadge.textContent =
    state.settings.provider === "demo" ? "Demo" : state.settings.provider === "openai" ? "OpenAI API" : "Local";
}

async function checkStatus() {
  updateHeaderPill();
  if (state.settings.provider === "demo") {
    statusDot.className = "status-dot demo";
    connectionBanner.classList.add("hidden");
    return;
  }

  try {
    const params = new URLSearchParams({
      provider: state.settings.provider,
      base_url: state.settings.baseUrl,
    });
    const res = await fetch(`/api/status?${params}`);
    const data = await res.json();

    detectedModels.innerHTML = "";
    if (data.models && data.models.length) {
      data.models.slice(0, 8).forEach((m) => {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "model-chip";
        chip.textContent = m;
        chip.onclick = () => {
          modelNameInput.value = m;
        };
        detectedModels.appendChild(chip);
      });
    }

    if (data.connected) {
      statusDot.className = "status-dot online";
      connectionBanner.classList.add("hidden");
      if (data.models && data.models.length && !data.models.includes(state.settings.model)) {
        const preferred = data.models.find((m) => m.toLowerCase().includes("qwen")) || data.models[0];
        state.settings.model = preferred;
        modelNameInput.value = preferred;
        localStorage.setItem("qwen_model", preferred);
        updateHeaderPill();
      }
    } else {
      statusDot.className = "status-dot";
      connectionBanner.classList.remove("hidden");
    }
  } catch {
    statusDot.className = "status-dot";
    connectionBanner.classList.remove("hidden");
  }
}

// ---------- Chats Persistence ----------
async function loadChats() {
  try {
    const res = await fetch("/api/chats");
    const data = await res.json();
    state.chats = data.chats || [];
  } catch {
    state.chats = [];
  }
  renderHistory();
  if (state.chats.length > 0) {
    selectChat(state.chats[0].id);
  } else {
    createNewChat();
  }
}

async function persistChats() {
  try {
    localStorage.setItem("qwen_chats_backup", JSON.stringify(state.chats));
  } catch {}
  try {
    await fetch("/api/chats", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chats: state.chats }),
    });
  } catch (e) {
    console.warn("Could not persist chats:", e);
  }
}

function createNewChat() {
  const id = "chat_" + Date.now();
  const chat = { id, title: "New scientific chat", messages: [] };
  state.chats.unshift(chat);
  state.activeChatId = id;
  renderHistory();
  renderMessages();
  persistChats();
  promptInput?.focus();
}

function getActiveChat() {
  return state.chats.find((c) => c.id === state.activeChatId);
}

function selectChat(id) {
  state.activeChatId = id;
  renderHistory();
  renderMessages();
}

function deleteChat(id, e) {
  e.stopPropagation();
  state.chats = state.chats.filter((c) => c.id !== id);
  if (state.activeChatId === id) {
    if (state.chats.length === 0) createNewChat();
    else state.activeChatId = state.chats[0].id;
  }
  renderHistory();
  renderMessages();
  persistChats();
}

function renderHistory() {
  chatHistoryList.innerHTML = "";
  state.chats.forEach((chat) => {
    const item = document.createElement("div");
    item.className = "history-item" + (chat.id === state.activeChatId ? " active" : "");
    item.onclick = () => selectChat(chat.id);

    const title = document.createElement("span");
    title.className = "history-title";
    title.textContent = chat.title || "New chat";

    const del = document.createElement("button");
    del.className = "history-delete";
    del.textContent = "✕";
    del.title = "Delete chat";
    del.onclick = (e) => deleteChat(chat.id, e);

    item.appendChild(title);
    item.appendChild(del);
    chatHistoryList.appendChild(item);
  });
}

// ---------- Message Rendering ----------
function renderMessages() {
  const chat = getActiveChat();
  messagesContainer.innerHTML = "";

  if (!chat || chat.messages.length === 0) {
    emptyState.classList.remove("hidden");
    return;
  }
  emptyState.classList.add("hidden");

  chat.messages.forEach((msg) => {
    appendMessageDOM(msg);
  });
  scrollToBottom();
}

function appendMessageDOM(msg) {
  const row = document.createElement("div");
  row.className = `msg-row ${msg.role}`;

  if (msg.role === "user") {
    const bubble = document.createElement("div");
    bubble.className = "user-bubble";

    if (msg.images && msg.images.length) {
      const imgWrap = document.createElement("div");
      imgWrap.className = "user-images";
      msg.images.forEach((src) => {
        const img = document.createElement("img");
        img.src = src;
        imgWrap.appendChild(img);
      });
      bubble.appendChild(imgWrap);
    }

    const txt = document.createElement("div");
    txt.textContent = msg.content;
    bubble.appendChild(txt);
    row.appendChild(bubble);
  } else {
    const block = document.createElement("div");
    block.className = "assistant-block";
    renderAssistantContent(block, msg.content, msg.thinking || "");
    row.appendChild(block);

    const actions = document.createElement("div");
    actions.className = "msg-actions";
    const copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "msg-action-btn";
    copyBtn.textContent = "Copy";
    copyBtn.onclick = () => {
      navigator.clipboard.writeText(msg.content || "");
      copyBtn.textContent = "Copied!";
      setTimeout(() => (copyBtn.textContent = "Copy"), 1500);
    };
    actions.appendChild(copyBtn);
    row.appendChild(actions);
  }

  messagesContainer.appendChild(row);
  return row;
}

function splitThinking(rawText) {
  let thinking = "";
  let body = rawText || "";
  const thinkRegex = /<think>([\s\S]*?)(<\/think>|$)/gi;
  body = body.replace(thinkRegex, (_, inner) => {
    thinking += inner.trim() + "\n";
    return "";
  });
  return { thinking: thinking.trim(), body: body.trim() };
}

async function fetchThumbnailSvg(title, icon) {
  const key = `${icon || ""}::${title || ""}`;
  if (state.thumbCache.has(key)) return state.thumbCache.get(key);
  try {
    const params = new URLSearchParams({ q: title || "", icon: icon || "" });
    const res = await fetch(`/api/thumbnail?${params}`);
    const data = await res.json();
    state.thumbCache.set(key, data.svg);
    return data.svg;
  } catch {
    return "";
  }
}

function renderAssistantContent(container, rawContent, extraThinking = "", isFinal = true) {
  const { thinking, body } = splitThinking(rawContent);
  const fullThinking = [extraThinking, thinking].filter(Boolean).join("\n").trim();

  container.innerHTML = "";

  if (fullThinking) {
    const thinkBox = document.createElement("div");
    thinkBox.className = "think-box";
    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "think-toggle";
    toggle.innerHTML = `<span>Qwen3 Reasoning</span><span>▾</span>`;

    const content = document.createElement("div");
    content.className = "think-content hidden";
    content.textContent = fullThinking;

    toggle.onclick = () => content.classList.toggle("hidden");
    thinkBox.appendChild(toggle);
    thinkBox.appendChild(content);
    container.appendChild(thinkBox);
  }

  // Extract custom fenced blocks (visual-cards, mermaid, chart, svg, or xml/html/untagged <svg>) before marked
  const placeholders = [];
  let processed = body.replace(/```([a-zA-Z0-9_-]*)[ \t]*\r?\n([\s\S]*?)```/gi, (full, lang, code) => {
    const l = (lang || "").toLowerCase();
    const trimmed = code.trim();
    if (["visual-cards", "mermaid", "chart", "svg"].includes(l)) {
      const idx = placeholders.length;
      placeholders.push({ lang: l, code: trimmed });
      return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n`;
    }
    if (["xml", "html", ""].includes(l) && /^<svg[\s>]/i.test(trimmed) && /<\/svg>$/i.test(trimmed)) {
      const idx = placeholders.length;
      placeholders.push({ lang: "svg", code: trimmed });
      return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n`;
    }
    if (["json", ""].includes(l)) {
      try {
        const parsed = JSON.parse(trimmed);
        const arr = Array.isArray(parsed)
          ? parsed
          : parsed?.["visual-cards"] || parsed?.cards || parsed?.components;
        if (Array.isArray(arr) && arr.length > 0 && arr[0]?.title) {
          const idx = placeholders.length;
          placeholders.push({ lang: "visual-cards", code: JSON.stringify(arr) });
          return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n`;
        }
      } catch {}
    }
    if (l === "" && /^(flowchart|graph|sequenceDiagram|stateDiagram|classDiagram)\b/i.test(trimmed)) {
      const idx = placeholders.length;
      placeholders.push({ lang: "mermaid", code: trimmed });
      return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n`;
    }
    return full;
  });

  // Also protect raw <svg>...</svg> blocks from Markdown paragraph splitting
  processed = processed.replace(/<svg\b[\s\S]*?<\/svg>/gi, (match) => {
    const idx = placeholders.length;
    placeholders.push({ lang: "svg", code: match.trim() });
    return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n`;
  });

  // Handle unclosed visual blocks: hide during streaming, auto-close & render when finished
  processed = processed.replace(/```(visual-cards|mermaid|chart|svg|xml|html|json)[ \t]*\r?\n([\s\S]*)$/i, (full, lang, partial) => {
    const l = lang.toLowerCase();
    if (isFinal) {
      // Split at next markdown heading/divider if the model forgot the closing ```
      const splitMatch = partial.match(/^([\s\S]*?)(\r?\n(?:---|#{1,4}\s)[\s\S]*)$/);
      const blockCode = (splitMatch ? splitMatch[1] : partial).trim();
      const trailing = splitMatch ? splitMatch[2] : "";
      if (l === "mermaid") {
        const idx = placeholders.length;
        placeholders.push({ lang: "mermaid", code: blockCode });
        return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n${trailing}`;
      }
      if (l === "visual-cards" || (l === "json" && blockCode.includes("visual-cards"))) {
        const idx = placeholders.length;
        placeholders.push({ lang: "visual-cards", code: blockCode });
        return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n${trailing}`;
      }
      if (l === "svg" || (["xml", "html"].includes(l) && blockCode.includes("<svg"))) {
        const closedSvg = blockCode.includes("</svg>") ? blockCode : blockCode + "\n</svg>";
        const idx = placeholders.length;
        placeholders.push({ lang: "svg", code: closedSvg });
        return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n${trailing}`;
      }
      if (l === "chart") {
        const idx = placeholders.length;
        placeholders.push({ lang: "chart", code: blockCode });
        return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n\n${trailing}`;
      }
      return full;
    }

    if (l === "visual-cards" || (l === "json" && partial.includes("visual-cards"))) {
      const partialCards = [];
      const objMatches = partial.match(/\{[^{}]*"title"\s*:\s*"[^"]*"[^{}]*\}/g) || [];
      for (const m of objMatches) {
        try {
          partialCards.push(JSON.parse(m));
        } catch {}
      }
      if (partialCards.length > 0) {
        const idx = placeholders.length;
        placeholders.push({ lang: "visual-cards", code: JSON.stringify(partialCards) });
        return `\n\n<div class="visual-slot" data-slot="${idx}"></div>\n<div class="visual-loading-pill"><div class="dot-pulse"><span></span><span></span><span></span></div><span>Building visual cards…</span></div>\n\n`;
      }
      return `\n\n<div class="visual-loading-pill"><div class="dot-pulse"><span></span><span></span><span></span></div><span>Building visual cards…</span></div>\n\n`;
    }
    if (["mermaid", "chart", "svg"].includes(l) || (["xml", "html"].includes(l) && partial.includes("<svg"))) {
      return `\n\n<div class="visual-loading-pill"><div class="dot-pulse"><span></span><span></span><span></span></div><span>Rendering visual diagram…</span></div>\n\n`;
    }
    return full;
  });

  // Hide unclosed raw <svg...> only while streaming
  if (!isFinal) {
    processed = processed.replace(/<svg\b[\s\S]*$/i, () => {
      return `\n\n<div class="visual-loading-pill"><div class="dot-pulse"><span></span><span></span><span></span></div><span>Rendering visual diagram…</span></div>\n\n`;
    });
  }

  const mdDiv = document.createElement("div");
  mdDiv.className = "markdown-body";
  mdDiv.innerHTML = window.marked ? marked.parse(processed) : processed;
  container.appendChild(mdDiv);

  // Hydrate visual slots
  const slots = mdDiv.querySelectorAll(".visual-slot");
  slots.forEach((slot) => {
    const idx = parseInt(slot.dataset.slot, 10);
    const item = placeholders[idx];
    if (!item) return;

    if (item.lang === "visual-cards") {
      hydrateVisualCards(slot, item.code);
    } else if (item.lang === "mermaid") {
      hydrateMermaid(slot, item.code);
    } else if (item.lang === "chart") {
      hydrateChart(slot, item.code);
    } else if (item.lang === "svg") {
      const box = document.createElement("div");
      box.className = "visual-embed-box";
      box.innerHTML = item.code;
      slot.replaceWith(box);
    }
  });

  // Add copy buttons to code blocks
  mdDiv.querySelectorAll("pre").forEach((pre) => {
    const btn = document.createElement("button");
    btn.className = "copy-code-btn";
    btn.textContent = "Copy";
    btn.onclick = () => {
      navigator.clipboard.writeText(pre.innerText.replace(/^Copy\n?/, ""));
      btn.textContent = "Copied!";
      setTimeout(() => (btn.textContent = "Copy"), 1500);
    };
    pre.appendChild(btn);
  });

  // Render KaTeX Math
  if (window.renderMathInElement) {
    renderMathInElement(mdDiv, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "$", right: "$", display: false },
        { left: "\\(", right: "\\)", display: false },
        { left: "\\[", right: "\\]", display: true },
      ],
      throwOnError: false,
    });
  }
}

async function hydrateVisualCards(slot, jsonText) {
  let items = [];
  try {
    const cleaned = jsonText.replace(/,\s*([\]}])/g, "$1");
    const parsed = JSON.parse(cleaned);
    items = Array.isArray(parsed)
      ? parsed
      : parsed?.["visual-cards"] || parsed?.cards || parsed?.components || [];
  } catch {
    slot.remove();
    return;
  }
  if (!Array.isArray(items) || items.length === 0) {
    slot.remove();
    return;
  }

  const list = document.createElement("div");
  list.className = "visual-cards-list";

  for (const card of items) {
    const row = document.createElement("div");
    row.className = "visual-card-item";

    const thumb = document.createElement("div");
    thumb.className = "visual-card-thumb";
    thumb.title = "Click to zoom";
    const svgHtml = await fetchThumbnailSvg(card.title || "", card.icon || "");
    thumb.innerHTML = svgHtml;
    thumb.onclick = () => openLightbox(svgHtml, `${card.title || ""} — ${card.description || ""}`);

    const body = document.createElement("div");
    body.className = "visual-card-body";

    const title = document.createElement("div");
    title.className = "visual-card-title";
    title.textContent = card.title || "";

    const desc = document.createElement("div");
    desc.className = "visual-card-desc";
    desc.textContent = card.description || "";

    body.appendChild(title);
    body.appendChild(desc);
    row.appendChild(thumb);
    row.appendChild(body);
    list.appendChild(row);
  }

  slot.replaceWith(list);
}

function sanitizeMermaid(raw) {
  let s = (raw || "").trim();
  // 1. Fix dotted & solid Unicode arrows first
  s = s
    .replace(/-\.-\s*[→➔➜►]/g, "-.->")
    .replace(/-\.\s*[→➔➜►]/g, "-.->")
    .replace(/[→➔➜►]/g, "-->")
    .replace(/—>/g, "-->");

  // 2. Auto-quote unquoted [...] labels containing special chars like (), /, +, :, '
  s = s.replace(/(\b[A-Za-z0-9_]+)\[([^\[\]\n]+)\]/g, (full, id, inner) => {
    const trimmed = inner.trim();
    // Keep cylinder [(...)] or already-quoted ["..."] intact unless it has extra text after )
    if (trimmed.startsWith('"') && trimmed.endsWith('"')) return full;
    if (trimmed.startsWith("(") && trimmed.endsWith(")") && !trimmed.slice(1, -1).includes(")")) {
      return full;
    }
    const safe = trimmed.replace(/-->/g, "to").replace(/"/g, "'");
    if (/[()/:+&',]/.test(safe)) {
      return `${id}["${safe}"]`;
    }
    return full;
  });

  // 3. Ensure spaces around arrows if jammed
  s = s.replace(/(-->|-\.->)\|([^|\n]+)\|([A-Za-z0-9_])/g, "$1|$2| $3");
  return s;
}

async function hydrateMermaid(slot, code) {
  const box = document.createElement("div");
  box.className = "visual-embed-box";
  slot.replaceWith(box);
  if (!window.mermaid) {
    box.textContent = code;
    return;
  }
  const cleanCode = sanitizeMermaid(code);
  try {
    const id = "mmd_" + Math.random().toString(36).slice(2, 9);
    const { svg } = await mermaid.render(id, cleanCode);
    box.innerHTML = svg;
  } catch {
    try {
      // Retry without style/classDef lines if those caused a parse error
      const stripped = cleanCode
        .split("\n")
        .filter((line) => !/^\s*(style|classDef|linkStyle)\b/i.test(line))
        .join("\n");
      const id2 = "mmd_" + Math.random().toString(36).slice(2, 9);
      const { svg } = await mermaid.render(id2, stripped);
      box.innerHTML = svg;
    } catch {
      box.innerHTML = `<pre><code>${code}</code></pre>`;
    }
  }
}

function hydrateChart(slot, jsonText) {
  const box = document.createElement("div");
  box.className = "visual-embed-box";
  const canvas = document.createElement("canvas");
  box.appendChild(canvas);
  slot.replaceWith(box);

  if (!window.Chart) return;
  try {
    const cfg = JSON.parse(jsonText);
    cfg.options = cfg.options || {};
    cfg.options.plugins = cfg.options.plugins || {};
    cfg.options.plugins.legend = { labels: { color: "#cbd5e1" } };
    cfg.options.scales = cfg.options.scales || {
      x: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(255,255,255,0.06)" } },
      y: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(255,255,255,0.06)" } },
    };
    new Chart(canvas, cfg);
  } catch {
    box.innerHTML = `<pre><code>${jsonText}</code></pre>`;
  }
}

// ---------- Sending & Streaming ----------
async function sendMessage(overrideText = null) {
  if (state.isStreaming) {
    state.abortController?.abort();
    return;
  }

  const text = (overrideText !== null ? overrideText : promptInput.value).trim();
  if (!text && state.pendingImages.length === 0) return;

  const chat = getActiveChat();
  if (!chat) return;

  emptyState.classList.add("hidden");

  const userMsg = {
    role: "user",
    content: text,
    images: state.pendingImages.length ? [...state.pendingImages] : undefined,
  };
  chat.messages.push(userMsg);
  if (chat.messages.length === 1 && text) {
    chat.title = text.slice(0, 42) + (text.length > 42 ? "…" : "");
    renderHistory();
  }
  persistChats();

  appendMessageDOM(userMsg);

  // Clear composer
  if (overrideText === null) promptInput.value = "";
  promptInput.style.height = "auto";
  state.pendingImages = [];
  renderImagePreviews();
  updateSendButton();

  // Prepare assistant placeholder
  const assistantMsg = { role: "assistant", content: "", thinking: "" };
  chat.messages.push(assistantMsg);
  const assistantRow = appendMessageDOM(assistantMsg);
  const assistantBlock = assistantRow.querySelector(".assistant-block");
  assistantBlock.innerHTML = `<div class="thinking-dots"><div class="dot-pulse"><span></span><span></span><span></span></div><span>Generating with ${state.settings.model}…</span></div>`;
  scrollToBottom();

  setStreamingState(true);
  state.abortController = new AbortController();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: state.abortController.signal,
      body: JSON.stringify({
        messages: chat.messages.slice(0, -1),
        model: state.settings.model,
        provider: state.settings.provider,
        base_url: state.settings.baseUrl,
        temperature: state.settings.temperature,
        scientific_mode: scientificToggle.checked,
        enable_thinking: thinkingToggle.checked,
      }),
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let renderScheduled = false;

    const scheduleRender = () => {
      if (renderScheduled) return;
      renderScheduled = true;
      requestAnimationFrame(() => {
        renderScheduled = false;
        renderAssistantContent(assistantBlock, assistantMsg.content, assistantMsg.thinking, false);
        scrollToBottom();
      });
    };

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        if (!line.startsWith("data:")) continue;
        const raw = line.slice(5).trim();
        if (!raw) continue;
        try {
          const evt = JSON.parse(raw);
          if (evt.type === "token") {
            assistantMsg.content += evt.content;
            scheduleRender();
          } else if (evt.type === "thinking") {
            assistantMsg.thinking += evt.content;
            scheduleRender();
          } else if (evt.type === "error") {
            assistantMsg.content += `\n\n> **Connection Notice:** ${evt.content}`;
            scheduleRender();
          }
        } catch {}
      }
    }
    renderAssistantContent(assistantBlock, assistantMsg.content, assistantMsg.thinking);
  } catch (err) {
    if (err.name !== "AbortError") {
      assistantMsg.content = `**Error:** ${err.message}`;
      renderAssistantContent(assistantBlock, assistantMsg.content);
    }
  } finally {
    setStreamingState(false);
    persistChats();
    scrollToBottom();
  }
}

function setStreamingState(streaming) {
  state.isStreaming = streaming;
  if (streaming) {
    sendIcon.classList.add("hidden");
    stopIcon.classList.remove("hidden");
    sendBtn.disabled = false;
  } else {
    sendIcon.classList.remove("hidden");
    stopIcon.classList.add("hidden");
    updateSendButton();
  }
}

function updateSendButton() {
  if (state.isStreaming) return;
  sendBtn.disabled = !promptInput.value.trim() && state.pendingImages.length === 0;
}

function scrollToBottom() {
  chatScroll.scrollTop = chatScroll.scrollHeight;
}

// ---------- Image Attachments ----------
attachBtn.onclick = () => imageInput.click();
imageInput.onchange = (e) => {
  const files = Array.from(e.target.files || []);
  files.forEach((file) => {
    const reader = new FileReader();
    reader.onload = () => {
      state.pendingImages.push(reader.result);
      renderImagePreviews();
      updateSendButton();
    };
    reader.readAsDataURL(file);
  });
  imageInput.value = "";
};

function renderImagePreviews() {
  imagePreviewBar.innerHTML = "";
  if (state.pendingImages.length === 0) {
    imagePreviewBar.classList.add("hidden");
    return;
  }
  imagePreviewBar.classList.remove("hidden");
  state.pendingImages.forEach((src, i) => {
    const chip = document.createElement("div");
    chip.className = "preview-chip";
    chip.innerHTML = `<img src="${src}" alt="attachment" /><button class="preview-remove" type="button">✕</button>`;
    chip.querySelector(".preview-remove").onclick = () => {
      state.pendingImages.splice(i, 1);
      renderImagePreviews();
      updateSendButton();
    };
    imagePreviewBar.appendChild(chip);
  });
}

// ---------- Voice Input ----------
let recognition = null;
micBtn.onclick = () => {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    alert("Voice input is supported in Chrome / Edge browsers.");
    return;
  }
  if (recognition) {
    recognition.stop();
    recognition = null;
    micBtn.classList.remove("recording");
    return;
  }
  recognition = new SpeechRec();
  recognition.lang = "en-US";
  recognition.interimResults = false;
  micBtn.classList.add("recording");
  recognition.onresult = (e) => {
    const transcript = e.results[0][0].transcript;
    promptInput.value = (promptInput.value + " " + transcript).trim();
    updateSendButton();
  };
  recognition.onend = () => {
    micBtn.classList.remove("recording");
    recognition = null;
  };
  recognition.start();
};

// ---------- Event Listeners ----------
toggleSidebarBtn.onclick = () => sidebar.classList.toggle("collapsed");
closeSidebarBtn.onclick = () => sidebar.classList.add("collapsed");
newChatBtn.onclick = createNewChat;

promptInput.addEventListener("input", () => {
  promptInput.style.height = "auto";
  promptInput.style.height = Math.min(promptInput.scrollHeight, 160) + "px";
  updateSendButton();
});

promptInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    if (!sendBtn.disabled) sendMessage();
  }
});

sendBtn.onclick = () => sendMessage();

chatScroll.addEventListener("scroll", () => {
  const nearBottom = chatScroll.scrollHeight - chatScroll.scrollTop - chatScroll.clientHeight < 140;
  scrollBottomBtn.classList.toggle("hidden", nearBottom);
});
scrollBottomBtn.onclick = scrollToBottom;

document.querySelectorAll(".preset-item, .quick-card").forEach((el) => {
  el.onclick = () => {
    const p = el.dataset.prompt;
    if (!p) return;
    const active = getActiveChat();
    if (active && active.messages.length > 0) {
      createNewChat();
    }
    sendMessage(p);
  };
});

enableDemoBtn.onclick = () => {
  state.settings.provider = "demo";
  localStorage.setItem("qwen_provider", "demo");
  loadSettingsToModal();
  checkStatus();
};

// Settings Modal
openSettingsBtn.onclick = () => settingsModal.classList.remove("hidden");
modelPill.onclick = () => settingsModal.classList.remove("hidden");
closeSettingsBtn.onclick = () => settingsModal.classList.add("hidden");

providerSelect.onchange = () => {
  if (providerSelect.value === "ollama" && baseUrlInput.value.includes("1234")) {
    baseUrlInput.value = "http://localhost:11434";
  } else if (providerSelect.value === "openai" && baseUrlInput.value.includes("11434")) {
    baseUrlInput.value = "http://localhost:1234/v1";
  }
};

tempSlider.oninput = () => {
  tempValue.textContent = tempSlider.value;
};

testSaveBtn.onclick = async () => {
  state.settings.provider = providerSelect.value;
  state.settings.baseUrl = baseUrlInput.value.trim() || "http://localhost:11434";
  state.settings.model = modelNameInput.value.trim() || "qwen3:4b";
  state.settings.temperature = parseFloat(tempSlider.value);

  localStorage.setItem("qwen_provider", state.settings.provider);
  localStorage.setItem("qwen_base_url", state.settings.baseUrl);
  localStorage.setItem("qwen_model", state.settings.model);
  localStorage.setItem("qwen_temp", state.settings.temperature);

  await checkStatus();
  settingsModal.classList.add("hidden");
};

init();
