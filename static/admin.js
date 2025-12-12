function authHeader() {
  const pwd = document.getElementById('adminPassword').value || '';
  return { 'Content-Type': 'application/json', 'X-Admin-Auth': pwd };
}

async function loadSettings() {
  const res = await fetch('/api/settings');
  const data = await res.json();
  if (data.backgroundColor) document.getElementById('bgColor').value = data.backgroundColor;
  if (data.funds !== undefined) document.getElementById('fundsInput').value = data.funds;
}

async function saveSettings() {
  const backgroundColor = document.getElementById('bgColor').value;
  const funds = document.getElementById('fundsInput').value;
  const res = await fetch('/api/admin/settings', {
    method: 'PUT',
    headers: authHeader(),
    body: JSON.stringify({ backgroundColor, funds })
  });
  if (res.status === 401) return alert('Unauthorized. Check password.');
  const data = await res.json();
  alert('Settings saved.');
}

async function loadFaqs() {
  const res = await fetch('/api/faqs');
  const data = await res.json();
  const list = document.getElementById('adminFaqList');
  list.innerHTML = '';
  data.forEach(f => {
    const li = document.createElement('li');
    const left = document.createElement('div');
    left.innerHTML = `<strong>${f.id}.</strong> ${f.question}`;
    const actions = document.createElement('div');
    actions.className = 'actions';

    const editBtn = document.createElement('button');
    editBtn.textContent = 'Edit';
    editBtn.onclick = () => {
      document.getElementById('faqId').value = f.id;
      document.getElementById('faqQuestion').value = f.question;
      document.getElementById('faqAnswer').value = f.answer;
      window.scrollTo({ top: 0, behavior: 'smooth' });
    };

    const delBtn = document.createElement('button');
    delBtn.textContent = 'Delete';
    delBtn.onclick = async () => {
      if (!confirm('Delete this FAQ?')) return;
      const res = await fetch(`/api/admin/faqs/${f.id}`, { method: 'DELETE', headers: authHeader() });
      if (res.status === 401) return alert('Unauthorized. Check password.');
      await loadFaqs();
    };

    actions.appendChild(editBtn);
    actions.appendChild(delBtn);
    li.appendChild(left);
    li.appendChild(actions);
    list.appendChild(li);
  });
}

async function submitFaq(e) {
  e.preventDefault();
  const id = document.getElementById('faqId').value;
  const question = document.getElementById('faqQuestion').value.trim();
  const answer = document.getElementById('faqAnswer').value.trim();
  if (!question || !answer) return alert('Provide question and answer');

  let url = '/api/admin/faqs';
  let method = 'POST';
  if (id) { url = `/api/admin/faqs/${id}`; method = 'PUT'; }

  const res = await fetch(url, { method, headers: authHeader(), body: JSON.stringify({ question, answer }) });
  if (res.status === 401) return alert('Unauthorized. Check password.');
  document.getElementById('faqForm').reset();
  await loadFaqs();
}

window.addEventListener('DOMContentLoaded', () => {
  loadSettings();
  loadFaqs();
  document.getElementById('saveSettings').addEventListener('click', saveSettings);
  document.getElementById('faqForm').addEventListener('submit', submitFaq);
  document.getElementById('resetFaq').addEventListener('click', () => document.getElementById('faqForm').reset());
});
