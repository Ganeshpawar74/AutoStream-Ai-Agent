// Minimal vanilla JS for chat interaction (script.js)
const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('message-input');
const sendBtn = document.getElementById('send-btn');
const typingEl = document.getElementById('typing-indicator');

function formatTime(date=new Date()){ const h = date.getHours().toString().padStart(2,'0'); const m = date.getMinutes().toString().padStart(2,'0'); return `${h}:${m}`; }

function appendMessage(text, kind='agent'){
  const wrapper = document.createElement('div');
  wrapper.className = `message ${kind === 'user' ? 'user-message' : 'agent-message'}`;
  const body = document.createElement('div'); body.className = 'message-body';

  // Safely escape HTML and convert newlines into paragraphs / <br>
  const escapeHtml = (unsafe) => unsafe.replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":"&#39;"})[c]);
  const normalized = text.replace(/\r\n/g,'\n');
  const html = escapeHtml(normalized).replace(/\n\n+/g,'</p><p>').replace(/\n/g,'<br>');
  body.innerHTML = `<p>${html}</p>`;

  const meta = document.createElement('div'); meta.className = 'meta';
  const time = document.createElement('time'); time.className = 'timestamp'; time.textContent = formatTime(); meta.appendChild(time);
  wrapper.appendChild(body); wrapper.appendChild(meta);
  messagesEl.appendChild(wrapper);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function showTyping(show=true){ typingEl.classList.toggle('visible', show); typingEl.setAttribute('aria-hidden', !show); messagesEl.scrollTop = messagesEl.scrollHeight; }

function mockAgentReply(userText){ // simple canned reply - replace with fetch() to backend
  const lc = userText.toLowerCase();
  if(lc.includes('price')||lc.includes('cost')||lc.includes('plan')) return "Our plans: Basic $29/mo, Pro $79/mo (4K, AI captions).";
  if(lc.includes('feature')||lc.includes('features')) return "We offer uploading, analytics, AI captions (Pro), and more.";
  if(lc.includes('refund')||lc.includes('policy')) return "We have a 30-day money-back guarantee and round-the-clock support.";
  return "Thanks for asking — we'll follow up with more details. Would you like to get started?";
}

const API_URL = window.__AUTOSTREAM_API__ || '/chat';
let conversationId = localStorage.getItem('conversation_id') || null;

async function sendMessage(){
  const val = inputEl.value.trim(); if(!val) return;
  appendMessage(val, 'user');
  inputEl.value = '';
  inputEl.focus();

  showTyping(true);

  const payload = { conversation_id: conversationId, message: val };

  try{
    const resp = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if(!resp.ok){
      throw new Error(`Server error: ${resp.status}`);
    }

    const data = await resp.json();

    // Store/refresh conversation id
    if(data.conversation_id){
      conversationId = data.conversation_id;
      localStorage.setItem('conversation_id', conversationId);
    }

    // Simulate small typing delay for UX
    await new Promise(r => setTimeout(r, 600 + Math.random()*800));

    showTyping(false);

    if(data.agent_message) appendMessage(data.agent_message, 'agent');

    // Update conversation state debug panel if present
    try{
      const stateEl = document.getElementById('conv-state-json');
      if(stateEl && data.conversation_state){
        stateEl.textContent = JSON.stringify(data.conversation_state, null, 2);
      }
    }catch(e){ /* ignore */ }


  }catch(err){
    console.error('Chat error', err);
    showTyping(false);
    appendMessage('Sorry, something went wrong connecting to the agent.', 'agent');
  }
}

sendBtn.addEventListener('click', sendMessage);
inputEl.addEventListener('keydown', (e)=>{ if(e.key === 'Enter' && !e.shiftKey){ e.preventDefault(); sendMessage(); } });

// Expose appendMessage for integration use (e.g., backend responses)
window.chatAPI = { appendMessage };
