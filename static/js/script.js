const chatForm = document.getElementById('chatForm');
const chatInput = document.getElementById('chatInput');
const chatMessages = document.getElementById('chatMessages');
const typingRow = document.getElementById('typingRow');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');
const introPanel = document.getElementById('introPanel');
const chatPanel = document.getElementById('chatPanel');
const askAiBtn = document.getElementById('askAiBtn');
const backBtn = document.getElementById('backBtn');

askAiBtn.addEventListener('click', () => {
  introPanel.classList.add('leaving');
  chatPanel.classList.add('open');
  chatInput.focus();
});

backBtn.addEventListener('click', () => {
  chatPanel.classList.remove('open');
  introPanel.classList.remove('leaving');
});

const STORAGE_KEY = 'astrolinx_history';

let history = loadHistory();
renderHistory();

function loadHistory() {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveHistory() {
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(history));
}

function renderHistory() {
  history.forEach((turn) => {
    addBubble(turn.text, turn.role === 'user' ? 'user' : 'bot');
  });
  scrollToBottom();
}

function addBubble(text, kind) {
  const wrap = document.createElement('div');
  wrap.className = `msg msg-${kind}`;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  wrap.appendChild(bubble);
  chatMessages.appendChild(wrap);
  scrollToBottom();
  return wrap;
}

function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function setTyping(show) {
  typingRow.hidden = !show;
  if (show) scrollToBottom();
}

chatForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;

  addBubble(message, 'user');
  history.push({ role: 'user', text: message });
  saveHistory();

  chatInput.value = '';
  chatInput.focus();
  sendBtn.disabled = true;
  setTyping(true);

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, history }),
    });

    const data = await res.json();
    setTyping(false);

    if (!res.ok) {
      const detail = data.error || 'Something went wrong.';
      addBubble(detail, 'error');
    } else {
      addBubble(data.reply, 'bot');
      history.push({ role: 'model', text: data.reply });
      saveHistory();
    }
  } catch (err) {
    setTyping(false);
    addBubble('Network error — please check your connection and try again.', 'error');
  } finally {
    sendBtn.disabled = false;
  }
});

clearBtn.addEventListener('click', () => {
  history = [];
  saveHistory();
  chatMessages.innerHTML = '';
  addBubble("Hi, I'm AstroLinx. Ask me anything — I'm listening.", 'bot');
});
