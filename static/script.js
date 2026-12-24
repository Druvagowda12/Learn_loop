/**
 * Learnloop Client JavaScript
 * Handles:
 * - AI-Integrated Multilingual Chatbot Drawer (EN, HI, KN) with API Key support
 * - Quiz interactive feedback & stepper navigation
 * - UI micro-interactions & Demo Auto-fills
 */

// ============================================================================
// 1. Multilingual Chatbot Drawer Controller & AI Integration
// ============================================================================
let chatLanguage = 'en';
let isChatOpen = false;

const GREETINGS = {
  en: "Hello! I am your **Learnloop AI Study Assistant**.\n\nI can help you master concepts in C Programming, Digital Electronics, Circuit Analysis, and Engineering Mathematics, or navigate your quizzes and recommendations.\n\nWhat would you like to learn today?",
  hi: "नमस्ते! मैं आपका **Learnloop AI अध्ययन सहायक** हूँ।\n\nमैं C प्रोग्रामिंग, डिजिटल इलेक्ट्रॉनिक्स, सर्किट विश्लेषण और इंजीनियरिंग गणित के प्रश्नों में आपकी सहायता कर सकता हूँ।\n\nआप क्या सीखना चाहते हैं?",
  kn: "ನಮಸ್ಕಾರ! ನಾನು ನಿಮ್ಮ **Learnloop AI ಕಲಿಕಾ ಸಹಾಯಕ**.\n\nನಾನು C ಪ್ರೋಗ್ರಾಮಿಂಗ್, ಡಿಜಿಟಲ್ ಎಲೆಕ್ಟ್ರಾನಿಕ್ಸ್, ಸರ್ಕ್ಯೂಟ್ ಮತ್ತು ಎಂಜಿನಿಯರಿಂಗ್ ಗಣಿತದ ಪರಿಕಲ್ಪನೆಗಳಲ್ಲಿ ನಿಮಗೆ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.\n\nನೀವು ಇಂದು ಯಾವ ವಿಷಯದ ಬಗ್ಗೆ ತಿಳಿದುಕೊಳ್ಳಲು ಬಯಸುತ್ತೀರಿ?"
};

const PLACEHOLDERS = {
  en: "Ask any engineering question (e.g. What is KVL?)...",
  hi: "कोई भी प्रश्न पूछें (उदा. KVL क्या है?)...",
  kn: "ಪ್ರಶ್ನೆ ಕೇಳಿ (ಉದಾ. KVL ಎಂದರೇನು?)..."
};

const DISCLAIMERS = {
  en: "AI-assisted study guidance for engineering topics.",
  hi: "इंजीनियरिंग विषयों के लिए AI-आधारित अध्ययन मार्गदर्शन।",
  kn: "ಎಂಜಿನಿಯರಿಂಗ್ ವಿಷಯಗಳಿಗೆ AI-ಆಧಾರಿತ ಕಲಿಕಾ ಮಾರ್ಗದರ್ಶನ."
};

function toggleChatDrawer() {
  const drawer = document.getElementById('chat-drawer');
  const iconOpen = document.getElementById('chat-icon-open');
  const iconClose = document.getElementById('chat-icon-close');

  if (!drawer) return;

  isChatOpen = !isChatOpen;
  if (isChatOpen) {
    drawer.classList.remove('hidden-drawer');
    if (iconOpen) iconOpen.classList.add('hidden');
    if (iconClose) iconClose.classList.remove('hidden');

    // If chat is empty, insert initial greeting
    const messagesContainer = document.getElementById('chat-messages');
    if (messagesContainer && messagesContainer.children.length === 0) {
      appendChatMessage('assistant', GREETINGS[chatLanguage]);
    }

    const input = document.getElementById('chat-input');
    if (input) setTimeout(() => input.focus(), 150);
  } else {
    drawer.classList.add('hidden-drawer');
    if (iconOpen) iconOpen.classList.remove('hidden');
    if (iconClose) iconClose.classList.add('hidden');
  }
}

function setChatLanguage(lang) {
  if (!['en', 'hi', 'kn'].includes(lang)) return;
  chatLanguage = lang;

  // Update button active styles
  ['en', 'hi', 'kn'].forEach(l => {
    const btn = document.getElementById(`btn-lang-${l}`);
    if (btn) {
      if (l === lang) {
        btn.className = "px-2.5 py-1 rounded-md transition-all bg-white text-[#10222c] shadow-sm font-bold";
      } else {
        btn.className = "px-2.5 py-1 rounded-md transition-all text-gray-600 hover:text-black font-medium";
      }
    }
  });

  // Update placeholder and disclaimer
  const input = document.getElementById('chat-input');
  if (input) input.placeholder = PLACEHOLDERS[lang] || PLACEHOLDERS.en;

  const disclaimer = document.getElementById('chat-disclaimer-text');
  if (disclaimer) disclaimer.innerText = DISCLAIMERS[lang] || DISCLAIMERS.en;

  // Add system note in stream about language change
  appendChatMessage('system', `Language set to ${lang === 'hi' ? 'हिन्दी' : (lang === 'kn' ? 'ಕನ್ನಡ' : 'English')}`);
}

// ----------------------------------------------------------------------------
// Clean Markdown Formatter for Chat Messages & Quiz Code Blocks
// ----------------------------------------------------------------------------
function escapeHtmlChars(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function formatSingleLineCode(rawCode) {
  const code = String(rawCode || '').replace(/\r\n/g, '\n').replace(/\r/g, '\n').trim();
  if (!code || code.includes('\n')) return code;

  // Only auto-expand C-like single-line snippets containing braces, semicolons, or #include
  if (!/(#include\s*<|;|[{}\n])/.test(code)) return code;

  // Protect for(...) semicolons and string literals
  const protectedTokens = [];
  let work = code.replace(/"(?:\\.|[^"\\])*"/g, m => {
    protectedTokens.push(m);
    return `__STR_${protectedTokens.length - 1}__`;
  });
  work = work.replace(/\bfor\s*\(([^)]*)\)/g, (m, inner) => {
    protectedTokens.push(`for (${inner.replace(/\s+/g, ' ').trim()})`);
    return `__FOR_${protectedTokens.length - 1}__`;
  });

  work = work
    .replace(/(#include\s*(?:<[^>]+>|"[^"]+"))\s*/g, '$1\n')
    .replace(/\{\s*/g, '{\n')
    .replace(/\s*\}/g, '\n}\n')
    .replace(/;\s*/g, ';\n');

  protectedTokens.forEach((tok, idx) => {
    work = work.replace(`__FOR_${idx}__`, tok).replace(`__STR_${idx}__`, tok);
  });

  let indent = 0;
  const formattedLines = [];
  work.split('\n').forEach(rawLine => {
    const line = rawLine.trim();
    if (!line) return;
    if (line.startsWith('}')) indent = Math.max(0, indent - 1);
    formattedLines.push('    '.repeat(indent) + line);
    if (line.endsWith('{')) indent += 1;
  });

  return formattedLines.join('\n');
}

window.copyChatCode = function (btn) {
  const wrapper = btn ? btn.closest('.chat-code-wrapper') : null;
  const codeEl = wrapper ? wrapper.querySelector('.chat-code-box code') : null;
  if (!codeEl) return;
  const textToCopy = codeEl.textContent || '';
  const showCopied = () => {
    const prev = btn.textContent;
    btn.textContent = 'Copied!';
    setTimeout(() => { btn.textContent = prev || 'Copy'; }, 1500);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(textToCopy).then(showCopied).catch(() => showCopied());
  } else {
    showCopied();
  }
};

window.formatQuizTextWithCode = function (rawText) {
  if (!rawText) return '';
  let text = String(rawText).replace(/\r\n/g, '\n').replace(/\r/g, '\n');

  const codePlaceholders = [];
  text = text.replace(/```([a-zA-Z0-9_-]*)\n?([\s\S]*?)```/g, (match, lang, code) => {
    const formatted = formatSingleLineCode(code);
    const escaped = escapeHtmlChars(formatted);
    codePlaceholders.push(`<pre class="quiz-code-box"><code>${escaped}</code></pre>`);
    return `__QUIZ_CODE_${codePlaceholders.length - 1}__`;
  });

  const mathPlaceholders = [];
  text = text.replace(/\$\$([\s\S]*?)\$\$/g, (match, expr) => {
    mathPlaceholders.push(`$$${escapeHtmlChars(expr)}$$`);
    return `__QUIZ_MATH_${mathPlaceholders.length - 1}__`;
  });
  text = text.replace(/(^|[^\\])\$([^\n$]+?)\$/g, (match, prefix, expr) => {
    mathPlaceholders.push(`$${escapeHtmlChars(expr)}$`);
    return `${prefix}__QUIZ_MATH_${mathPlaceholders.length - 1}__`;
  });

  text = escapeHtmlChars(text);
  text = text.replace(/`([^`\n]+)`/g, '<code class="chat-inline-code">$1</code>');
  text = text.replace(/\n/g, '<br>');

  mathPlaceholders.forEach((mHtml, idx) => {
    text = text.replace(`__QUIZ_MATH_${idx}__`, mHtml);
  });
  codePlaceholders.forEach((cHtml, idx) => {
    text = text.replace(`__QUIZ_CODE_${idx}__`, cHtml);
  });

  return text;
};

window.formatQuizOptionWithCode = function (rawText) {
  if (!rawText) return '';
  let text = String(rawText)
    .replace(/\\r\\n/g, '\n')
    .replace(/\\n/g, '\n')
    .replace(/\\t/g, '    ')
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '\n');

  // Strip any residual markdown code fences
  const hadFence = /```[a-zA-Z0-9_-]*[\s\S]*?```/.test(text);
  text = text.replace(/```[a-zA-Z0-9_-]*\s*\n?/g, '').replace(/```/g, '').trim();

  const looksLikeCode =
    hadFence ||
    /\n/.test(text) ||
    /(#include\s*<|int\s+main\s*\(|for\s*\(|while\s*\(|do\s*\{|printf\s*\(|scanf\s*\()/.test(text);

  if (looksLikeCode) {
    const formatted = formatSingleLineCode(text);
    return `<pre class="quiz-option-code"><code>${escapeHtmlChars(formatted)}</code></pre>`;
  }

  // Keep KaTeX math intact while safely escaping HTML
  return window.formatQuizTextWithCode(text);
};

function formatMarkdown(text) {
  if (!text) return '';
  let safe = String(text).replace(/\r\n/g, '\n').replace(/\r/g, '\n');

  // Code blocks: ```lang ... ```
  const codePlaceholders = [];
  safe = safe.replace(/```([a-zA-Z0-9_-]*)\n?([\s\S]*?)```/g, (match, lang, code) => {
    const langLabel = escapeHtmlChars((lang || 'code').trim() || 'code');
    const formatted = formatSingleLineCode(code);
    const escaped = escapeHtmlChars(formatted);
    const htmlBlock =
      `<div class="chat-code-wrapper">` +
        `<div class="chat-code-header">` +
          `<span>${langLabel}</span>` +
          `<button type="button" class="chat-copy-btn" onclick="copyChatCode(this)">Copy</button>` +
        `</div>` +
        `<pre class="chat-code-box"><code>${escaped}</code></pre>` +
      `</div>`;
    codePlaceholders.push(htmlBlock);
    return `__CHAT_CODE_${codePlaceholders.length - 1}__`;
  });

  safe = escapeHtmlChars(safe);

  // Protect Display Math $$...$$ and Inline Math $...$ for KaTeX auto-render
  const mathPlaceholders = [];
  safe = safe.replace(/\$\$([\s\S]*?)\$\$/g, (match, expr) => {
    mathPlaceholders.push(`<div class="katex-display-card my-2 p-2.5 bg-white/80 border-l-4 border-[#e8a33d] rounded-r-xl overflow-x-auto">$$${expr}$$</div>`);
    return `__CHAT_MATH_${mathPlaceholders.length - 1}__`;
  });
  safe = safe.replace(/(^|[^\\])\$([^\n$]+?)\$/g, (match, prefix, expr) => {
    mathPlaceholders.push(`<span class="katex-inline">$${expr}$</span>`);
    return `${prefix}__CHAT_MATH_${mathPlaceholders.length - 1}__`;
  });

  // Inline code: `code`
  safe = safe.replace(/`([^`]+)`/g, '<code class="chat-inline-code">$1</code>');

  // Bold: **text**
  safe = safe.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-bold text-[#10222c]">$1</strong>');

  // Bullet points
  safe = safe.replace(/^[•\-\*]\s+(.+)$/gm, '<li class="ml-3.5 list-disc my-0.5">$1</li>');

  // Newlines to <br> to preserve line breaks cleanly
  safe = safe.replace(/\n/g, '<br>');

  mathPlaceholders.forEach((mHtml, idx) => {
    safe = safe.replace(`__CHAT_MATH_${idx}__`, mHtml);
  });
  codePlaceholders.forEach((cHtml, idx) => {
    safe = safe.replace(`__CHAT_CODE_${idx}__`, cHtml);
  });

  return safe;
}

function appendChatMessage(sender, text) {
  const container = document.getElementById('chat-messages');
  if (!container) return;

  const msgDiv = document.createElement('div');
  msgDiv.className = 'fade-in flex flex-col ' + (sender === 'user' ? 'items-end' : 'items-start');

  const bubble = document.createElement('div');
  if (sender === 'user') {
    bubble.className = 'chat-bubble chat-bubble-user max-w-[85%] bg-[#10222c] text-white p-3.5 rounded-2xl rounded-tr-sm text-xs sm:text-sm leading-relaxed shadow-sm whitespace-pre-wrap break-words';
    bubble.innerText = text;
  } else if (sender === 'assistant') {
    bubble.className = 'chat-bubble chat-bubble-assistant max-w-[85%] bg-[#f6f3ed] border border-[#e2dacd] text-[#1d2b33] p-3.5 rounded-2xl rounded-tl-sm text-xs sm:text-sm leading-relaxed shadow-sm whitespace-pre-wrap break-words font-sans';
    bubble.innerHTML = formatMarkdown(text);
  } else {
    // system note
    bubble.className = 'text-[10.5px] italic text-gray-500 py-1 text-center w-full font-mono';
    bubble.innerText = text;
  }

  msgDiv.appendChild(bubble);
  container.appendChild(msgDiv);
  if (sender === 'assistant' && typeof window.renderLearnloopMath === 'function') {
    window.renderLearnloopMath(bubble);
  }
  container.scrollTop = container.scrollHeight;
}

async function handleChatSubmit(event) {
  event.preventDefault();
  const input = document.getElementById('chat-input');
  if (!input) return;

  const query = input.value.trim();
  if (!query) return;

  // Clear input
  input.value = '';

  // Render user bubble
  appendChatMessage('user', query);

  // Non-blocking multimodal learning style tracking
  if (typeof window.logLearningStyle === 'function') {
    window.logLearningStyle('chatbot', null);
  }

  // Render compact 3-line pulsing shimmer skeleton while AI Tutor generates response
  const container = document.getElementById('chat-messages');
  const typingDiv = document.createElement('div');
  typingDiv.id = 'chat-typing-indicator';
  typingDiv.setAttribute('aria-label', 'Learnloop AI generating response');
  typingDiv.className = 'fade-in skeleton-card w-[82%] max-w-[300px] p-3.5 rounded-2xl rounded-tl-sm border-[#e2dacd] bg-[#fbf8f1]';
  typingDiv.innerHTML = `
    <div class="flex items-center gap-1.5 mb-2.5">
      <span class="w-2 h-2 rounded-full bg-[#1b4332]"></span>
      <span class="w-2 h-2 rounded-full bg-[#d4af37]"></span>
      <div class="skeleton h-2.5 w-24 rounded-full"></div>
    </div>
    <div class="skeleton skeleton-line w-[94%]"></div>
    <div class="skeleton skeleton-line w-[78%]"></div>
    <div class="skeleton skeleton-line w-[56%]"></div>
  `;
  container.appendChild(typingDiv);
  container.scrollTop = container.scrollHeight;

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: query,
        lang: chatLanguage
      })
    });

    const data = await res.json();
    typingDiv.remove();

    appendChatMessage('assistant', data.answer);
  } catch (err) {
    typingDiv.remove();
    appendChatMessage('assistant', "Network connection error: Unable to reach the assistant. Please try again shortly.");
  }
}

// ----------------------------------------------------------------------------
// Global Demo Account Auto-Fill Helper
// ----------------------------------------------------------------------------
function fillDemo(email, pass, chipId) {
  const emailField = document.getElementById('email');
  const passField = document.getElementById('password');
  if (emailField) emailField.value = email;
  if (passField) passField.value = pass;

  // Visual feedback for selected chip
  document.querySelectorAll('.demo-chip').forEach(c => {
    c.classList.remove('ring-2', 'ring-[#1a6b5f]', 'bg-emerald-50');
  });
  if (chipId) {
    const activeChip = document.getElementById(chipId);
    if (activeChip) {
      activeChip.classList.add('ring-2', 'ring-[#1a6b5f]', 'bg-emerald-50');
    }
  }

  // Flash border highlight on fields
  if (emailField && passField) {
    emailField.classList.add('ring-2', 'ring-emerald-400');
    passField.classList.add('ring-2', 'ring-emerald-400');
    setTimeout(() => {
      emailField.classList.remove('ring-2', 'ring-emerald-400');
      passField.classList.remove('ring-2', 'ring-emerald-400');
    }, 600);
  }
}

// ----------------------------------------------------------------------------
// Global Password Visibility Toggle
// ----------------------------------------------------------------------------
function togglePasswordVisibility() {
  const passInput = document.getElementById('password');
  const eyeShow = document.getElementById('eye-icon-show');
  const eyeHide = document.getElementById('eye-icon-hide');
  if (!passInput) return;

  if (passInput.type === 'password') {
    passInput.type = 'text';
    if (eyeShow) eyeShow.classList.add('hidden');
    if (eyeHide) eyeHide.classList.remove('hidden');
  } else {
    passInput.type = 'password';
    if (eyeShow) eyeShow.classList.remove('hidden');
    if (eyeHide) eyeHide.classList.add('hidden');
  }
}

// ----------------------------------------------------------------------------
// Global Website Multilingual Switcher (Smooth Client & Server i18n)
// ----------------------------------------------------------------------------
let currentTranslations = {};

async function loadTranslations(lang) {
  try {
    const res = await fetch(`/api/translations/${lang}`);
    if (res.ok) {
      currentTranslations = await res.json();
      return currentTranslations;
    }
  } catch (err) {
    console.warn('Could not load translations:', err);
  }
  return null;
}

function applyTranslations(dict) {
  if (!dict) return;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) {
      if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
        if (el.placeholder) el.placeholder = dict[key];
      } else {
        el.textContent = dict[key];
      }
    }
  });
  const htmlEl = document.querySelector('html');
  if (htmlEl) htmlEl.setAttribute('lang', dict['lang'] || 'en');
}

function toggleMobileNav() {
  const drawer = document.getElementById('mobile-nav-drawer');
  const hamIcon = document.getElementById('hamburger-icon');
  const closeIcon = document.getElementById('close-icon');
  const btn = document.getElementById('mobile-menu-btn');
  if (!drawer) return;
  const isHidden = drawer.classList.contains('hidden');
  if (isHidden) {
    drawer.classList.remove('hidden');
    if (hamIcon) hamIcon.classList.add('hidden');
    if (closeIcon) closeIcon.classList.remove('hidden');
    if (btn) btn.setAttribute('aria-expanded', 'true');
  } else {
    drawer.classList.add('hidden');
    if (hamIcon) hamIcon.classList.remove('hidden');
    if (closeIcon) closeIcon.classList.add('hidden');
    if (btn) btn.setAttribute('aria-expanded', 'false');
  }
}

function showSectionSkeleton(contentId, skeletonId) {
  const contentEl = document.getElementById(contentId);
  const skeletonEl = document.getElementById(skeletonId);
  if (contentEl && skeletonEl) {
    contentEl.classList.add('hidden');
    skeletonEl.classList.remove('hidden');
    return true;
  }
  return false;
}

function hideAllSectionSkeletons() {
  [
    ['study-notes-content', 'notes-skeleton-loader'],
    ['quiz-form', 'quiz-skeleton-loader'],
    ['resources-grid', 'resources-skeleton-grid'],
    ['app-main-content', 'global-page-skeleton']
  ].forEach(([cId, sId]) => {
    const cEl = document.getElementById(cId);
    const sEl = document.getElementById(sId);
    if (cEl && sEl) {
      sEl.classList.add('hidden');
      cEl.classList.remove('hidden');
    }
  });
}

// ----------------------------------------------------------------------------
// Global Lightweight Loading System (Top Progress Bar, Button Spinners & Fetch)
// ----------------------------------------------------------------------------
window.LearnloopLoader = (function () {
  let trickleTimer = null;
  let hideTimer = null;
  let progress = 0;

  function getBar() {
    return document.getElementById('global-top-loader');
  }

  function start() {
    const bar = getBar();
    if (!bar) return;
    if (hideTimer) {
      clearTimeout(hideTimer);
      hideTimer = null;
    }
    if (trickleTimer) return;
    progress = Math.max(progress, 18);
    bar.classList.add('active');
    bar.style.width = `${progress}%`;
    trickleTimer = setInterval(() => {
      progress = Math.min(progress + (90 - progress) * 0.18, 90);
      bar.style.width = `${progress}%`;
    }, 180);
  }

  function done() {
    const bar = getBar();
    if (trickleTimer) {
      clearInterval(trickleTimer);
      trickleTimer = null;
    }
    if (!bar) return;
    if (!bar.classList.contains('active')) return;
    bar.style.width = '100%';
    hideTimer = setTimeout(() => {
      bar.classList.remove('active');
      setTimeout(() => {
        if (!bar.classList.contains('active')) {
          progress = 0;
          bar.style.width = '0%';
        }
      }, 200);
    }, 140);
  }

  function reset() {
    if (trickleTimer) {
      clearInterval(trickleTimer);
      trickleTimer = null;
    }
    if (hideTimer) {
      clearTimeout(hideTimer);
      hideTimer = null;
    }
    progress = 0;
    const bar = getBar();
    if (bar) {
      bar.classList.remove('active');
      bar.style.width = '0%';
    }
  }

  return { start, done, reset };
})();

function restoreLoadingButtons() {
  document.querySelectorAll('[data-loading-active="1"]').forEach(btn => {
    btn.disabled = false;
    if (btn.dataset.originalHtml !== undefined) {
      btn.innerHTML = btn.dataset.originalHtml;
    }
    delete btn.dataset.loadingActive;
  });
}

window.logLearningStyle = function (formatType, topicId = null) {
  if (!['video', 'notes', 'chatbot'].includes(formatType)) return;
  try {
    fetch('/log-interaction', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        format_type: formatType,
        topic_id: topicId !== undefined && topicId !== null && topicId !== '' ? Number(topicId) : null
      }),
      keepalive: true
    }).catch(() => { });
  } catch (e) { }
};

// Wrap global fetch() so async API actions show top loader & re-render KaTeX safely if needed
(function hookGlobalFetch() {
  if (typeof window.fetch !== 'function' || window.__learnloopFetchHooked) return;
  window.__learnloopFetchHooked = true;
  const nativeFetch = window.fetch.bind(window);
  let activeFetches = 0;

  window.fetch = async function (...args) {
    const url = typeof args[0] === 'string' ? args[0] : (args[0] && args[0].url) || '';
    const isPrefetch = url.includes('/api/translations/') || url.includes('/log-interaction');
    if (!isPrefetch) {
      activeFetches++;
      if (activeFetches === 1) window.LearnloopLoader.start();
    }
    try {
      return await nativeFetch(...args);
    } finally {
      if (!isPrefetch) {
        activeFetches = Math.max(0, activeFetches - 1);
        if (activeFetches === 0) window.LearnloopLoader.done();
        setTimeout(() => {
          if (typeof window.renderLearnloopMath === 'function') {
            window.renderLearnloopMath(document.body);
          }
        }, 0);
      }
    }
  };
})();

// Internal link navigation & Back-button safety
document.addEventListener('click', (ev) => {
  if (ev.defaultPrevented || ev.button !== 0 || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.altKey) return;
  const link = ev.target.closest('a[href]');
  if (!link) return;
  const href = (link.getAttribute('href') || '').trim();
  if (!href || href.startsWith('#') || href.startsWith('javascript:')) return;
  if (link.hasAttribute('download') || link.getAttribute('target') === '_blank') return;
  try {
    const targetUrl = new URL(link.href, window.location.origin);
    if (targetUrl.origin !== window.location.origin) return;
    if (targetUrl.pathname === window.location.pathname && targetUrl.search === window.location.search && targetUrl.hash) return;
  } catch (e) {
    return;
  }
  window.LearnloopLoader.start();
});

window.addEventListener('beforeunload', () => {
  window.LearnloopLoader.start();
});

document.addEventListener('DOMContentLoaded', () => {
  window.LearnloopLoader.reset();
  hideAllSectionSkeletons();
  restoreLoadingButtons();
});

window.addEventListener('pageshow', () => {
  window.LearnloopLoader.reset();
  hideAllSectionSkeletons();
  restoreLoadingButtons();
});

// Global Form Submit Spinners + Double-Submission Guard
document.addEventListener('submit', (ev) => {
  const form = ev.target;
  if (!form || form.tagName !== 'FORM') return;
  if (ev.defaultPrevented || form.dataset.noLoader === 'true') return;
  if (typeof form.checkValidity === 'function' && !form.hasAttribute('novalidate') && !form.checkValidity()) return;

  window.LearnloopLoader.start();
  const submitter = ev.submitter || form.querySelector('button[type="submit"], button:not([type]), input[type="submit"]');
  if (submitter && submitter.tagName === 'BUTTON' && submitter.dataset.loadingActive !== '1') {
    submitter.dataset.originalHtml = submitter.innerHTML;
    submitter.dataset.loadingActive = '1';
    submitter.disabled = true;
    const isGet = (form.getAttribute('method') || 'GET').toUpperCase() === 'GET';
    const label = form.dataset.loadingText || (isGet ? 'Loading...' : 'Submitting...');
    submitter.innerHTML = `<span class="btn-spinner" aria-hidden="true"></span><span>${label}</span>`;
  }
});

function switchLanguage(lang) {
  if (!['en', 'hi', 'kn'].includes(lang)) return;

  // 1. Immediately start top progress bar & reveal shimmer skeleton on notes/quiz/resources or fallback global container
  window.LearnloopLoader.start();
  const shownLocal =
    showSectionSkeleton('study-notes-content', 'notes-skeleton-loader') ||
    showSectionSkeleton('quiz-form', 'quiz-skeleton-loader') ||
    showSectionSkeleton('resources-grid', 'resources-skeleton-grid');
  if (!shownLocal) {
    showSectionSkeleton('app-main-content', 'global-page-skeleton');
  }

  // 2. Immediately set cookie and localStorage so every navigation and click carries the chosen language
  document.cookie = `learnloop_lang=${lang};path=/;max-age=2592000;SameSite=Lax`;
  try {
    localStorage.setItem('learnloop_lang', lang);
  } catch (e) { }

  // 3. Navigate via /set_language to immediately render ALL page contents in the chosen language in 1 click
  window.location.href = `/set_language/${lang}`;
}

// ----------------------------------------------------------------------------
// Initialize on DOM load
// ----------------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return null;
  }

  const savedLang = getCookie('learnloop_lang') || localStorage.getItem('learnloop_lang') || (document.body && document.body.getAttribute('data-user-lang')) || 'en';

  if (['en', 'hi', 'kn'].includes(savedLang)) {
    // 1. Highlight navbar language buttons accurately
    document.querySelectorAll('.lang-btn').forEach(btn => {
      if (btn.getAttribute('data-lang') === savedLang) {
        btn.className = "lang-btn px-2.5 py-1 rounded-lg transition-all font-semibold bg-[#e8a33d] text-[#10222c] shadow-sm";
      } else {
        btn.className = "lang-btn px-2.5 py-1 rounded-lg transition-all font-semibold text-gray-300 hover:text-white hover:bg-white/10";
      }
    });

    // 2. Set Chatbot language
    if (typeof setChatLanguage === 'function') {
      setChatLanguage(savedLang);
    }

    // 3. Translate all elements marked with data-i18n on the current page
    loadTranslations(savedLang).then(dict => {
      if (dict) applyTranslations(dict);
    });
  }

  // Safely guard AI badge state if custom handler is present
  if (typeof updateAiBadge === 'function') {
    try {
      const hasKey = typeof getUserApiKey === 'function' ? !!getUserApiKey() : false;
      updateAiBadge(hasKey);
    } catch (e) { }
  }

  // Trigger subtle shake animation on error alerts
  const errorAlerts = document.querySelectorAll('[role="alert"].bg-red-50');
  errorAlerts.forEach(alert => {
    alert.classList.add('animate-shake');
  });

  // Auto-close mobile navigation drawer on viewport expansion
  window.addEventListener('resize', () => {
    if (window.innerWidth >= 768) {
      const drawer = document.getElementById('mobile-nav-drawer');
      const hamIcon = document.getElementById('hamburger-icon');
      const closeIcon = document.getElementById('close-icon');
      const btn = document.getElementById('mobile-menu-btn');
      if (drawer && !drawer.classList.contains('hidden')) {
        drawer.classList.add('hidden');
        if (hamIcon) hamIcon.classList.remove('hidden');
        if (closeIcon) closeIcon.classList.add('hidden');
        if (btn) btn.setAttribute('aria-expanded', 'false');
      }
    }
  });
});

// ----------------------------------------------------------------------------
// Copy Code to Clipboard for Study Notes Syntax Cards
// ----------------------------------------------------------------------------
function copyCode(btn) {
  if (!btn) return;
  const card = btn.closest('.code-card');
  if (!card) return;
  const pre = card.querySelector('pre');
  if (!pre) return;
  const text = pre.innerText || pre.textContent;

  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => {
      const original = btn.innerText;
      btn.innerText = 'Copied!';
      btn.classList.add('text-emerald-400');
      setTimeout(() => {
        btn.innerText = original;
        btn.classList.remove('text-emerald-400');
      }, 2000);
    }).catch(() => fallbackCopy(text, btn));
  } else {
    fallbackCopy(text, btn);
  }
}

function fallbackCopy(text, btn) {
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    const original = btn.innerText;
    btn.innerText = 'Copied!';
    btn.classList.add('text-emerald-400');
    setTimeout(() => {
      btn.innerText = original;
      btn.classList.remove('text-emerald-400');
    }, 2000);
  } catch (err) {
    console.error('Failed to copy code snippet:', err);
  }
}

// ----------------------------------------------------------------------------
// Embedded In-App YouTube Video Player Modal
// ----------------------------------------------------------------------------
let activeVideoModalRecommendationsUrl = '';

function extractYouTubeVideoId(url) {
  if (!url || typeof url !== 'string') return null;
  const trimmed = url.trim();
  if (!trimmed) return null;

  // Match standard watch?v=, youtu.be/, embed/, shorts/, or live/ URLs
  const patterns = [
    /(?:youtube\.com\/watch\?(?:.*&)?v=)([A-Za-z0-9_-]{6,})/,
    /(?:youtu\.be\/)([A-Za-z0-9_-]{6,})/,
    /(?:youtube(?:-nocookie)?\.com\/(?:embed|shorts|live)\/)([A-Za-z0-9_-]{6,})/
  ];
  for (const regex of patterns) {
    const match = trimmed.match(regex);
    if (match && match[1]) {
      return match[1];
    }
  }

  try {
    const parsed = new URL(trimmed);
    const vParam = parsed.searchParams.get('v');
    if (vParam) return vParam;
  } catch (e) { }

  return null;
}

function toYouTubeNoCookieEmbedUrl(url) {
  const videoId = extractYouTubeVideoId(url);
  if (!videoId) return null;
  return `https://www.youtube-nocookie.com/embed/${encodeURIComponent(videoId)}?autoplay=1&rel=0`;
}

function openVideoModal(title, url, options = {}) {
  const modal = document.getElementById('video-player-modal');
  const titleEl = document.getElementById('video-modal-title');
  const iframe = document.getElementById('video-modal-iframe');
  const fallbackEl = document.getElementById('video-modal-fallback');
  const fallbackLink = document.getElementById('video-modal-fallback-link');
  const externalLink = document.getElementById('video-modal-external-link');
  const notesBtn = document.getElementById('video-modal-notes-btn');
  const retryBtn = document.getElementById('video-modal-retry-btn');

  if (!modal || !iframe) return;

  if (titleEl) {
    titleEl.textContent = title || 'Video Lecture';
  }

  const rawUrl = (url || '#').trim();
  const embedUrl = toYouTubeNoCookieEmbedUrl(rawUrl);
  const dialog = document.getElementById('video-player-modal-dialog');
  const modalSkeleton = document.getElementById('video-modal-skeleton');

  if (dialog) {
    dialog.classList.remove('modal-dialog-animate');
    void dialog.offsetWidth;
    dialog.classList.add('modal-dialog-animate');
  }

  if (embedUrl) {
    if (modalSkeleton) modalSkeleton.classList.remove('hidden');
    iframe.onload = () => {
      if (modalSkeleton) modalSkeleton.classList.add('hidden');
    };
    iframe.src = embedUrl;
    iframe.classList.remove('hidden');
    if (fallbackEl) fallbackEl.classList.add('hidden');
  } else {
    if (modalSkeleton) modalSkeleton.classList.add('hidden');
    iframe.src = '';
    iframe.classList.add('hidden');
    if (fallbackEl) fallbackEl.classList.remove('hidden');
    if (fallbackLink) fallbackLink.href = rawUrl;
  }

  if (externalLink) {
    externalLink.href = rawUrl;
  }

  if (notesBtn) {
    if (options && options.notesUrl) {
      notesBtn.href = options.notesUrl;
      notesBtn.classList.remove('hidden');
    } else {
      notesBtn.href = '#';
      notesBtn.classList.add('hidden');
    }
  }

  if (retryBtn) {
    if (options && options.retryQuizUrl) {
      retryBtn.href = options.retryQuizUrl;
      retryBtn.classList.remove('hidden');
    } else {
      retryBtn.href = '#';
      retryBtn.classList.add('hidden');
    }
  }

  activeVideoModalRecommendationsUrl = (options && options.recommendationsUrl) ? options.recommendationsUrl : '';

  // Non-blocking multimodal learning style tracking for video opens
  if (typeof window.logLearningStyle === 'function') {
    let vidTopicId = (options && options.topicId) ? options.topicId : null;
    if (!vidTopicId && options && options.retryQuizUrl) {
      const m = String(options.retryQuizUrl).match(/\/quiz\/(\d+)/);
      if (m) vidTopicId = Number(m[1]);
    }
    if (!vidTopicId && options && (options.notesUrl || options.recommendationsUrl)) {
      const m2 = String(options.notesUrl || options.recommendationsUrl).match(/[?&]topic_id=(\d+)/);
      if (m2) vidTopicId = Number(m2[1]);
    }
    window.logLearningStyle('video', vidTopicId);
  }

  modal.classList.remove('hidden');
  modal.classList.add('flex');
  document.body.style.overflow = 'hidden';

  const closeBtn = document.getElementById('video-modal-close-btn');
  if (closeBtn) {
    setTimeout(() => closeBtn.focus(), 50);
  }
}

function closeVideoModal() {
  const modal = document.getElementById('video-player-modal');
  const iframe = document.getElementById('video-modal-iframe');
  const fallbackEl = document.getElementById('video-modal-fallback');

  if (iframe) {
    iframe.src = '';
  }
  if (fallbackEl) {
    fallbackEl.classList.add('hidden');
  }
  if (modal) {
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }
  document.body.style.overflow = '';
}

function handleVideoModalBackdropClick(event) {
  const modal = document.getElementById('video-player-modal');
  if (modal && event.target === modal) {
    closeVideoModal();
  }
}

function handleVideoModalBackAction() {
  const targetUrl = activeVideoModalRecommendationsUrl;
  closeVideoModal();
  if (targetUrl) {
    window.location.href = targetUrl;
  }
}

document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape') {
    const modal = document.getElementById('video-player-modal');
    if (modal && !modal.classList.contains('hidden')) {
      closeVideoModal();
    }
  }
});

// ----------------------------------------------------------------------------
// Progressive Web App (PWA) Service Worker & One-Tap Install Prompt
// ----------------------------------------------------------------------------
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch((err) => {
      console.warn('Service worker registration failed:', err);
    });
  });
}

let deferredPwaPrompt = null;

window.addEventListener('beforeinstallprompt', (event) => {
  event.preventDefault();
  deferredPwaPrompt = event;
  const installBtn = document.getElementById('pwa-install-btn');
  if (installBtn) {
    installBtn.classList.remove('hidden');
  }
});

document.addEventListener('DOMContentLoaded', () => {
  const installBtn = document.getElementById('pwa-install-btn');
  if (!installBtn) return;

  installBtn.addEventListener('click', async () => {
    if (!deferredPwaPrompt) return;
    deferredPwaPrompt.prompt();
    try {
      await deferredPwaPrompt.userChoice;
    } finally {
      deferredPwaPrompt = null;
      installBtn.classList.add('hidden');
    }
  });
});

window.addEventListener('appinstalled', () => {
  deferredPwaPrompt = null;
  const installBtn = document.getElementById('pwa-install-btn');
  if (installBtn) {
    installBtn.classList.add('hidden');
  }
});
