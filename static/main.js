function autoResize(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 140) + 'px';
}

function handleKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

function quickAsk(q) {
  document.getElementById('userInput').value = q;
  sendMessage();
}

function clearChat() {
  const msgs = document.getElementById('messages');
  msgs.innerHTML = `
    <div class="welcome" id="welcome">
      <div class="tricolor"><span></span><span></span><span></span></div>
      <h2>Nyaya Sahayak</h2>
      <p>Ask any question about Indian law — BNS, BNSS, BSA 2023 or the Constitution of India.</p>
    </div>`;
}

function addMessage(text, role) {
  const msgs = document.getElementById('messages');
  const welcome = document.getElementById('welcome');
  if (welcome) welcome.remove();

  const div = document.createElement('div');
  div.className = `message ${role}`;
  div.innerHTML = `
    <div class="msg-label">${role === 'user' ? 'You' : 'Legal AI'}</div>
    <div class="msg-bubble">${text}</div>
  `;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function showTyping() {
  const msgs = document.getElementById('messages');
  const div = document.createElement('div');
  div.className = 'message bot typing';
  div.id = 'typing-indicator';
  div.innerHTML = `
    <div class="msg-label">Legal AI</div>
    <div class="msg-bubble">
      <div class="dot"></div><div class="dot"></div><div class="dot"></div>
    </div>`;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function removeTyping() {
  const t = document.getElementById('typing-indicator');
  if (t) t.remove();
}

async function sendMessage() {
  const input = document.getElementById('userInput');
  const btn = document.getElementById('sendBtn');
  const question = input.value.trim();
  if (!question) return;

  input.value = '';
  input.style.height = 'auto';
  btn.disabled = true;

  addMessage(question, 'user');
  showTyping();

  try {
    const res = await fetch('/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question })
    });

    const data = await res.json();
    removeTyping();

    if (data.status === 'ok') {
      // ---- CHANGED HERE ----
      // now shows sources below the answer
      let answer = data.answer;
      if (data.sources && data.sources.length > 0) {
        const unique = [...new Set(data.sources)];
        answer += `\n\n📚 Sources: ${unique.join(", ")}`;
      }
      addMessage(answer, 'bot');
      // ---- END OF CHANGE ----
    } else {
      addMessage('Error: ' + data.answer, 'bot');
    }

  } catch (err) {
    removeTyping();
    addMessage('Could not reach server. Make sure FastAPI is running with: <code>uvicorn app:app --reload</code>', 'bot');
  } finally {
    btn.disabled = false;
    input.focus();
  }
}

