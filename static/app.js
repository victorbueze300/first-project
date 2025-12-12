async function fetchSettings() {
  const res = await fetch('/api/settings');
  const data = await res.json();
  if (data.backgroundColor) document.documentElement.style.setProperty('--bg', data.backgroundColor);
  if (data.funds !== undefined) document.getElementById('fundsValue').textContent = data.funds;
}

async function fetchFaqs() {
  const res = await fetch('/api/faqs');
  const data = await res.json();
  const list = document.getElementById('faqList');
  list.innerHTML = '';
  data.slice(0, 10).forEach(f => {
    const li = document.createElement('li');
    li.textContent = f.question;
    li.addEventListener('click', () => addMessage('user', f.question) || addMessage('bot', f.answer));
    list.appendChild(li);
  });
}

function addMessage(role, text) {
  const box = document.getElementById('messages');
  const item = document.createElement('div');
  item.className = 'message ' + role;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  item.appendChild(bubble);
  box.appendChild(item);
  box.scrollTop = box.scrollHeight;
}

async function sendMessage(text) {
  addMessage('user', text);
  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text })
    });
    const data = await res.json();
    addMessage('bot', data.reply || '');
  } catch (e) {
    addMessage('bot', 'Error contacting server.');
  }
}

window.addEventListener('DOMContentLoaded', () => {
  fetchSettings();
  fetchFaqs();

  const form = document.getElementById('chatForm');
  const input = document.getElementById('chatInput');
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const txt = input.value.trim();
    if (!txt) return;
    input.value = '';
    sendMessage(txt);
  });
});
