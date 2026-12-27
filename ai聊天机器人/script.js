/*
 * 大肥鱼 · 前端脚本
 * ------------------------------------------------------------------
 * 后端只需要实现一个接口：
 *
 *   POST /chat
 *   请求体：{ "messages": [ { "role": "user" | "assistant", "content": "..." }, ... ] }
 *   成功：  { "reply": "模型回复的文本" }
 *   失败：  HTTP 状态码非 2xx，最好返回 JSON：{ "detail": "错误原因" }
 *
 * 注意：
 * - 前端只发送 user / assistant 的历史；system 提示词由后端补上。
 * - API Key 只放在后端，前端代码里不能出现。
 * - style.css / script.js 用的是相对路径，接口用的是同源的 /chat，
 *   所以要通过 FastAPI 的地址打开页面（例如 http://127.0.0.1:8000/），
 *   不能直接双击 index.html（file:// 下发不出 /chat 请求）。
 */

const API_URL = "/chat";

// 先拿到页面里要用到的元素
const chatEl = document.getElementById("chat");
const welcomeEl = document.getElementById("welcome");
const formEl = document.getElementById("chat-form");
const inputEl = document.getElementById("message-input");
const sendBtn = document.getElementById("send-btn");
const newChatBtn = document.getElementById("new-chat-btn");

// 大肥鱼的头像图标（静态字符串，不含任何用户输入）
const FISH_SVG = `
  <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M39 32c0 8-6.5 14-15 14-8.8 0-16-6.3-16-14s7.2-14 16-14c8.5 0 15 6 15 14Z" fill="currentColor"/>
    <path d="M37.5 32 55 19.5c1.4-1 3.2 0 3.2 1.7v21.6c0 1.7-1.8 2.7-3.2 1.7L37.5 32Z" fill="currentColor"/>
    <circle cx="16" cy="28.5" r="2.8" fill="#087a72"/>
    <path d="M17 41c3 2 7 3 11 2.5" stroke="#087a72" stroke-width="2.2" stroke-linecap="round" opacity=".45"/>
    <circle cx="7" cy="19" r="2.4" fill="currentColor" opacity=".55"/>
    <circle cx="10.5" cy="12" r="1.4" fill="currentColor" opacity=".4"/>
  </svg>`;

// 发给后端的对话历史，只包含 user 和 assistant
let chatHistory = [];
// 是否正在等回复
let isSending = false;

/* ================= 输入框 ================= */

// 根据输入内容自动调整高度
function autoResize() {
  inputEl.style.height = "auto";
  inputEl.style.height = Math.min(inputEl.scrollHeight, 160) + "px";
}

// 没内容、或正在等回复时，发送按钮禁用
function updateSendButton() {
  sendBtn.disabled = isSending || inputEl.value.trim() === "";
}

inputEl.addEventListener("input", () => {
  autoResize();
  updateSendButton();
});

inputEl.addEventListener("keydown", (event) => {
  // Enter 发送，Shift + Enter 换行；输入法选字时的 Enter 不算
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    formEl.requestSubmit();
  }
});

/* ================= 渲染消息 ================= */

function nowText() {
  return new Date().toLocaleTimeString("zh-CN", {
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

function scrollToBottom() {
  chatEl.scrollTop = chatEl.scrollHeight;
}

function createAvatar() {
  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.innerHTML = FISH_SVG;
  return avatar;
}

// 添加一条消息：role 只能是 "user" 或 "assistant"
function appendMessage(role, content) {
  welcomeEl.hidden = true;

  const row = document.createElement("div");
  row.className = `message ${role}`;

  if (role === "assistant") {
    row.appendChild(createAvatar());
  }

  const body = document.createElement("div");
  body.className = "message-body";

  const meta = document.createElement("div");
  meta.className = "meta";

  const name = document.createElement("span");
  name.className = "name";
  name.textContent = role === "user" ? "你" : "大肥鱼";

  const time = document.createElement("span");
  time.textContent = nowText();

  meta.appendChild(name);
  meta.appendChild(time);

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  // 用 textContent 而不是 innerHTML：模型回复里就算带 <script> 也只会原样显示
  bubble.textContent = content;

  body.appendChild(meta);
  body.appendChild(bubble);
  row.appendChild(body);
  chatEl.appendChild(row);
  scrollToBottom();
}

// 显示"正在输入"的三个点，返回这个元素以便后面删掉
function showTyping() {
  const row = document.createElement("div");
  row.className = "message assistant typing";
  row.appendChild(createAvatar());

  const body = document.createElement("div");
  body.className = "message-body";

  const bubble = document.createElement("div");
  bubble.className = "bubble typing-bubble";
  bubble.setAttribute("aria-label", "大肥鱼正在输入");
  bubble.innerHTML = "<span></span><span></span><span></span>";

  body.appendChild(bubble);
  row.appendChild(body);
  chatEl.appendChild(row);
  scrollToBottom();
  return row;
}

function appendError(text) {
  const note = document.createElement("div");
  note.className = "error-note";
  note.setAttribute("role", "alert");
  note.textContent = text;
  chatEl.appendChild(note);
  scrollToBottom();
}

/* ================= 发送消息 ================= */

function setSending(value) {
  isSending = value;
  newChatBtn.disabled = value;
  formEl.classList.toggle("is-sending", value);
  updateSendButton();
}

async function sendMessage(rawText) {
  const text = rawText.trim();
  if (!text || isSending) return;

  // 1. 先在页面上显示用户的话，并放进历史
  appendMessage("user", text);
  chatHistory.push({ role: "user", content: text });

  inputEl.value = "";
  autoResize();
  setSending(true);

  const typing = showTyping();

  try {
    // 2. 把整个历史发给后端
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: chatHistory }),
    });

    // 后端出错时可能返回的不是 JSON，所以单独 try 一下
    let data = null;
    try {
      data = await res.json();
    } catch (parseError) {
      data = null;
    }

    if (!res.ok) {
      let reason = data && data.detail ? data.detail : `服务器返回 HTTP ${res.status}`;
      if (typeof reason !== "string") {
        reason = JSON.stringify(reason);
      }
      throw new Error(reason);
    }

    if (!data || typeof data.reply !== "string") {
      throw new Error("后端返回的 JSON 里缺少 reply 字段");
    }

    // 3. 成功：把回复放进历史，也显示出来
    chatHistory.push({ role: "assistant", content: data.reply });
    typing.remove();
    appendMessage("assistant", data.reply);
  } catch (error) {
    // 4. 失败：去掉三个点，把刚才那句 user 从历史里撤回，显示错误
    typing.remove();
    chatHistory.pop();
    appendError(`没收到回复：${error.message}`);
  } finally {
    setSending(false);
    inputEl.focus();
  }
}

formEl.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(inputEl.value);
});

/* ================= 欢迎页的建议按钮 ================= */

document.querySelectorAll(".suggestion").forEach((button) => {
  button.addEventListener("click", () => {
    sendMessage(button.dataset.prompt || "");
  });
});

/* ================= 新对话 ================= */

newChatBtn.addEventListener("click", () => {
  if (isSending) return;
  if (chatHistory.length > 0 && !window.confirm("要清空当前对话吗？")) return;

  chatHistory = [];
  chatEl.querySelectorAll(".message, .error-note").forEach((node) => node.remove());
  welcomeEl.hidden = false;

  inputEl.value = "";
  autoResize();
  updateSendButton();
  inputEl.focus();
  chatEl.scrollTop = 0;
});

/* ================= 页面打开时的初始化 ================= */

autoResize();
updateSendButton();
inputEl.focus({ preventScroll: true });
