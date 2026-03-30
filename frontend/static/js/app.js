/**
 * Petroleum AI Assistant — Frontend Application
 *
 * Handles session management, chat messaging, file uploads,
 * and report downloads via the backend API.
 */

// ─── State ──────────────────────────────────────────────────────────────────
let sessionId = null;
let uploadedFiles = [];
let isLoading = false;

// ─── DOM Elements ───────────────────────────────────────────────────────────
const $ = (id) => document.getElementById(id);

const messagesContainer = $("messagesContainer");
const welcomeScreen     = $("welcomeScreen");
const queryInput        = $("queryInput");
const sendBtn           = $("sendBtn");
const fileInput         = $("fileInput");
const dropzone          = $("dropzone");
const fileList          = $("fileList");
const sidebar           = $("sidebar");
const sidebarOverlay    = $("sidebarOverlay");
const menuToggle        = $("menuToggle");
const sessionInfo       = $("sessionInfo");
const downloadPdf       = $("downloadPdf");
const downloadExcel     = $("downloadExcel");

// ─── Session Initialisation ─────────────────────────────────────────────────

async function initSession() {
    try {
        const res = await fetch("/api/session", { method: "POST" });
        const data = await res.json();
        sessionId = data.session_id;
        sessionInfo.textContent = `Session: ${sessionId.substring(0, 8)}...`;
    } catch (err) {
        console.error("Failed to create session:", err);
        sessionInfo.textContent = "Connection error";
    }
}

initSession();

// ─── Textarea Auto-resize ───────────────────────────────────────────────────

queryInput.addEventListener("input", () => {
    queryInput.style.height = "auto";
    queryInput.style.height = Math.min(queryInput.scrollHeight, 150) + "px";
});

// ─── Send Message ───────────────────────────────────────────────────────────

async function sendMessage(query) {
    if (!query.trim() || isLoading || !sessionId) return;

    isLoading = true;
    sendBtn.disabled = true;

    // Hide welcome screen on first message
    if (welcomeScreen) welcomeScreen.style.display = "none";

    appendMessage("user", query);

    queryInput.value = "";
    queryInput.style.height = "auto";

    const typingEl = appendTypingIndicator();

    try {
        const res = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ session_id: sessionId, query }),
        });

        const data = await res.json();
        typingEl.remove();

        if (data.error) {
            appendMessage("assistant", `Error: ${data.error}`);
        } else {
            appendStructuredMessage(data.response);
        }
    } catch (err) {
        typingEl.remove();
        appendMessage("assistant", "Connection error. Please try again.");
        console.error(err);
    }

    isLoading = false;
    sendBtn.disabled = false;
    queryInput.focus();
}

// Send button click
sendBtn.addEventListener("click", () => sendMessage(queryInput.value));

// Enter key (Shift+Enter for new line)
queryInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage(queryInput.value);
    }
});

// Quick-start prompt buttons
document.querySelectorAll(".quick-prompt").forEach((btn) => {
    btn.addEventListener("click", () => sendMessage(btn.dataset.prompt));
});

// ─── Message Rendering ──────────────────────────────────────────────────────

/** Detect if text contains Arabic characters. */
function detectArabic(text) {
    return /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]/.test(text);
}

/** Append a plain text message bubble. */
function appendMessage(role, text) {
    const msgEl = document.createElement("div");
    msgEl.className = `message ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = role === "user" ? "U" : "\u2699";

    const body = document.createElement("div");
    body.className = "message-body";

    const textEl = document.createElement("div");
    textEl.className = "message-text";
    textEl.textContent = text;
    if (detectArabic(text)) textEl.setAttribute("dir", "rtl");

    body.appendChild(textEl);
    msgEl.appendChild(avatar);
    msgEl.appendChild(body);
    messagesContainer.appendChild(msgEl);
    scrollToBottom();
}

/** Append a structured assistant response with optional sections. */
function appendStructuredMessage(response) {
    const msgEl = document.createElement("div");
    msgEl.className = "message assistant";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "\u2699";

    const body = document.createElement("div");
    body.className = "message-body";

    // Main answer text
    const textEl = document.createElement("div");
    textEl.className = "message-text";
    textEl.textContent = response.answer || "";
    if (detectArabic(response.answer || "")) textEl.setAttribute("dir", "rtl");
    body.appendChild(textEl);

    // Collapsible structured sections
    const structured = document.createElement("div");
    structured.className = "structured-response";

    if (response.sources_used?.length) {
        structured.appendChild(createSection("sources", "\uD83D\uDCDA Sources Used", response.sources_used));
    }
    if (response.issues_detected?.length) {
        structured.appendChild(createSection("issues", "\u26A0\uFE0F Issues Detected", response.issues_detected));
    }
    if (response.recommendations?.length) {
        structured.appendChild(createSection("recommendations", "\u2705 Recommendations", response.recommendations));
    }

    body.appendChild(structured);
    msgEl.appendChild(avatar);
    msgEl.appendChild(body);
    messagesContainer.appendChild(msgEl);
    scrollToBottom();
}

/** Build a response section (sources / issues / recommendations). */
function createSection(type, title, items) {
    const section = document.createElement("div");
    section.className = `response-section ${type}`;

    if (items.some(detectArabic)) section.setAttribute("dir", "rtl");

    const h4 = document.createElement("h4");
    h4.textContent = title;
    section.appendChild(h4);

    const ul = document.createElement("ul");
    items.forEach((item) => {
        const li = document.createElement("li");
        li.textContent = item;
        ul.appendChild(li);
    });
    section.appendChild(ul);

    return section;
}

/** Show a typing indicator while waiting for Claude. */
function appendTypingIndicator() {
    const msgEl = document.createElement("div");
    msgEl.className = "message assistant";
    msgEl.id = "typingMessage";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "\u2699";

    const body = document.createElement("div");
    body.className = "message-body";

    const typing = document.createElement("div");
    typing.className = "typing-indicator";
    typing.innerHTML = "<span></span><span></span><span></span>";

    body.appendChild(typing);
    msgEl.appendChild(avatar);
    msgEl.appendChild(body);
    messagesContainer.appendChild(msgEl);
    scrollToBottom();
    return msgEl;
}

function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// ─── File Upload ────────────────────────────────────────────────────────────

dropzone.addEventListener("click", () => fileInput.click());

dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    handleFiles(e.dataTransfer.files);
});

fileInput.addEventListener("change", () => {
    handleFiles(fileInput.files);
    fileInput.value = "";
});

/** Upload each file to the server and update the sidebar list. */
async function handleFiles(files) {
    if (!sessionId) return;

    for (const file of files) {
        const formData = new FormData();
        formData.append("file", file);
        formData.append("session_id", sessionId);

        try {
            const res = await fetch("/api/upload", { method: "POST", body: formData });
            const data = await res.json();

            if (data.error) {
                alert(`Upload error: ${data.error}`);
            } else {
                uploadedFiles.push(data);
                renderFileList();
            }
        } catch (err) {
            alert("Failed to upload file.");
            console.error(err);
        }
    }
}

/** Render the sidebar file list from current state. */
function renderFileList() {
    fileList.innerHTML = "";

    uploadedFiles.forEach((file) => {
        const item = document.createElement("div");
        item.className = "file-item";

        let iconClass = "data";
        let iconText = "\uD83D\uDCC4";
        if (file.file_type === "pdf") {
            iconClass = "pdf";
        } else if (["png", "jpg", "jpeg", "gif", "bmp"].includes(file.file_type)) {
            iconClass = "image";
            iconText = "\uD83D\uDDBC";
        }

        const sizeStr = file.file_size > 1048576
            ? (file.file_size / 1048576).toFixed(1) + " MB"
            : (file.file_size / 1024).toFixed(1) + " KB";

        item.innerHTML = `
            <div class="file-icon ${iconClass}">${iconText}</div>
            <div class="file-info">
                <div class="file-name" title="${file.original_name}">${file.original_name}</div>
                <div class="file-size">${sizeStr}</div>
            </div>
            <button class="file-remove" data-id="${file.file_id}" title="Remove">&times;</button>
        `;

        item.querySelector(".file-remove").addEventListener("click", async (e) => {
            const fileId = e.target.dataset.id;
            try {
                await fetch(`/api/upload/${fileId}`, { method: "DELETE" });
                uploadedFiles = uploadedFiles.filter((f) => f.file_id != fileId);
                renderFileList();
            } catch (err) {
                console.error("Failed to delete file:", err);
            }
        });

        fileList.appendChild(item);
    });
}

// ─── Report Downloads ───────────────────────────────────────────────────────

downloadPdf.addEventListener("click", () => downloadReport("pdf"));
downloadExcel.addEventListener("click", () => downloadReport("excel"));

function downloadReport(format) {
    if (!sessionId) return;
    window.open(`/api/report/${sessionId}?format=${format}`, "_blank");
}

// ─── Mobile Sidebar Toggle ──────────────────────────────────────────────────

menuToggle.addEventListener("click", () => {
    sidebar.classList.toggle("open");
    sidebarOverlay.classList.toggle("show");
});

sidebarOverlay.addEventListener("click", () => {
    sidebar.classList.remove("open");
    sidebarOverlay.classList.remove("show");
});
