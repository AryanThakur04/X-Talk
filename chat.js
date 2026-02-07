(function () {
  const chatEl = document.getElementById('chat');
  const welcomeEl = document.getElementById('welcome');
  const form = document.getElementById('form');
  const input = document.getElementById('input');
  const sendBtn = document.getElementById('send');
  const langSelect = document.getElementById('lang');

  let messages = [];

  function hideWelcome() {
    if (welcomeEl) welcomeEl.hidden = true;
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function simpleMarkdownToHtml(text) {
    const escaped = escapeHtml(text);
    return escaped
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.+?)\*/g, '<em>$1</em>')
      .replace(/`(.+?)`/g, '<code>$1</code>')
      .replace(/\n/g, '<br>');
  }

  function appendMessage(role, content, isError) {
    hideWelcome();
    const wrap = document.createElement('div');
    wrap.className = 'msg ' + role;
    const avatar = document.createElement('div');
    avatar.className = 'msg-avatar';
    avatar.textContent = role === 'user' ? 'U' : 'X';
    const bubble = document.createElement('div');
    bubble.className = isError ? 'error-bubble' : 'msg-bubble';
    if (isError) {
      bubble.textContent = content;
    } else {
      bubble.innerHTML = simpleMarkdownToHtml(content);
    }
    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    chatEl.appendChild(wrap);
    chatEl.scrollTop = chatEl.scrollHeight;
    return wrap;
  }

  function showTyping() {
    const wrap = document.createElement('div');
    wrap.className = 'msg bot typing-indicator';
    wrap.innerHTML = '<div class="msg-avatar">X</div><div class="typing"><span></span><span></span><span></span></div>';
    chatEl.appendChild(wrap);
    chatEl.scrollTop = chatEl.scrollHeight;
    return wrap;
  }

  function removeTyping(el) {
    if (el && el.parentNode) el.parentNode.removeChild(el);
  }

  async function sendToApi() {
    const lang = langSelect ? langSelect.value : 'en';
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages, language: lang })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.error || 'Request failed');
    }
    return data.reply || '';
  }

  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    const raw = (input.value || '').trim();
    if (!raw) return;

    input.value = '';
    input.style.height = 'auto';

    messages.push({ role: 'user', content: raw });
    appendMessage('user', raw);

    sendBtn.disabled = true;
    const typingEl = showTyping();

    try {
      const reply = await sendToApi();
      messages.push({ role: 'assistant', content: reply });
      removeTyping(typingEl);
      appendMessage('assistant', reply);
    } catch (err) {
      removeTyping(typingEl);
      appendMessage('assistant', err.message || 'Something went wrong. Check your API key and try again.', true);
    }

    sendBtn.disabled = false;
  });

  input.addEventListener('input', function () {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 160) + 'px';
  });

  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      form.requestSubmit();
    }
  });
})();
