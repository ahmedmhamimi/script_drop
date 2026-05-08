/**
 * app/static/js/app.js — ScriptDrop client logic.
 * Vanilla JS only. Never uses innerHTML, eval, or localStorage.
 * All AI/user content inserted via textContent only.
 */

'use strict';

// ── State ────────────────────────────────────────────────────────────────────

const state = {
  topic: '',
  tone: 'educational',
  duration_minutes: 10,
  niche: '',
  hook_style: 'question',
  cta_goal: 'subscribe',
  script: '',
};

// ── DOM helpers ──────────────────────────────────────────────────────────────

function $(id) { return document.getElementById(id); }

function showEl(id) { const el = $(id); if (el) el.classList.remove('hidden'); }
function hideEl(id) { const el = $(id); if (el) el.classList.add('hidden'); }

function setLoading(isLoading, text) {
  if (isLoading) {
    showEl('loading-spinner');
    const t = $('loading-text');
    if (t) t.textContent = text || 'Generating...';
  } else {
    hideEl('loading-spinner');
  }
}

function showError(msg) {
  const banner = $('error-banner');
  if (!banner) return;
  banner.textContent = msg;
  banner.classList.remove('hidden');
  setTimeout(() => banner.classList.add('hidden'), 7000);
}

function hideError() {
  const banner = $('error-banner');
  if (banner) banner.classList.add('hidden');
}

// ── Form reading ─────────────────────────────────────────────────────────────

function readForm() {
  const topic = ($('topic') || {}).value || '';
  const tone = ($('tone') || {}).value || 'educational';
  const duration = parseInt(($('duration') || {}).value || '10', 10);
  const niche = ($('niche') || {}).value || '';
  const hook_style = ($('hook_style') || {}).value || 'question';
  const cta_goal = ($('cta_goal') || {}).value || 'subscribe';
  return { topic, tone, duration_minutes: duration, niche, hook_style, cta_goal };
}

// ── Teaser submit ────────────────────────────────────────────────────────────

async function submitTeaserForm(event) {
  if (event) event.preventDefault();
  hideError();

  const form = readForm();

  if (!form.topic || form.topic.trim().length < 3) {
    showError('Please enter your video topic (at least 3 characters).');
    return;
  }
  if (!form.niche || form.niche.trim().length < 2) {
    showError('Please enter your channel niche.');
    return;
  }

  Object.assign(state, form);

  const btn = $('teaser-btn');
  if (btn) { btn.disabled = true; btn.textContent = 'Generating hook...'; }
  setLoading(true, 'Generating your hook preview...');

  try {
    const res = await fetch('/api/teaser', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'same-origin',
      body: JSON.stringify({
        topic: form.topic,
        tone: form.tone,
        duration_minutes: form.duration_minutes,
        niche: form.niche,
      }),
    });

    const data = await res.json();

    if (!res.ok) {
      const errMsg = (data && data.detail) ? data.detail : 'Failed to generate teaser. Please try again.';
      showError(errMsg);
      return;
    }

    renderTeaser(data);
  } catch (err) {
    showError('Network error. Please check your connection and try again.');
  } finally {
    setLoading(false);
    if (btn) { btn.disabled = false; btn.textContent = 'Preview my hook — free →'; }
  }
}

// ── Render teaser ────────────────────────────────────────────────────────────

function renderTeaser(data) {
  const hookEl = $('hook-line');
  const line1El = $('blur-line-1');
  const line2El = $('blur-line-2');

  if (hookEl) hookEl.textContent = data.hook || '';
  if (line1El) line1El.textContent = (data.lines && data.lines[0]) ? data.lines[0] : '';
  if (line2El) line2El.textContent = (data.lines && data.lines[1]) ? data.lines[1] : '';

  showEl('teaser-section');
  hideEl('input-form-section');

  // Scroll to teaser
  const ts = $('teaser-section');
  if (ts) ts.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── Gumroad opener ───────────────────────────────────────────────────────────

function openGumroad() {
  // GUMROAD_PRODUCT_URL is injected inline from the template via a data attribute
  const link = document.body.getAttribute('data-gumroad-url')
    || 'https://app.gumroad.com/l/scriptdrop';
  window.open(link, '_blank', 'noopener,noreferrer');
}

// ── Generate submit ──────────────────────────────────────────────────────────

async function submitGenerateForm(event) {
  if (event) event.preventDefault();
  hideError();

  const keyInput = $('license-key-input');
  const licenseKey = keyInput ? keyInput.value.trim() : '';

  if (!licenseKey || licenseKey.length < 10) {
    showError('Please enter your Gumroad license key.');
    return;
  }

  const statusEl = $('key-status');
  if (statusEl) { statusEl.textContent = ''; statusEl.classList.add('hidden'); }

  const btn = $('generate-btn');
  if (btn) { btn.disabled = true; btn.textContent = 'Validating...'; }
  setLoading(true, 'Validating key and writing your full script...');

  try {
    const res = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'same-origin',
      body: JSON.stringify({
        topic: state.topic,
        tone: state.tone,
        duration_minutes: state.duration_minutes,
        niche: state.niche,
        hook_style: state.hook_style,
        cta_goal: state.cta_goal,
        license_key: licenseKey,
      }),
    });

    const data = await res.json();

    if (res.status === 402) {
      if (statusEl) {
        statusEl.textContent = '✗ Invalid or already-used license key. Check your Gumroad email.';
        statusEl.className = 'mt-2 text-xs text-red-400';
        statusEl.classList.remove('hidden');
      }
      return;
    }

    if (!res.ok) {
      const errMsg = (data && data.detail) ? data.detail : 'Script generation failed. Please try again.';
      showError(errMsg);
      return;
    }

    state.script = data.script || '';
    renderScript(data);
  } catch (err) {
    showError('Network error. Please check your connection and try again.');
  } finally {
    setLoading(false);
    if (btn) { btn.disabled = false; btn.textContent = 'Generate →'; }
  }
}

// ── Render full script ───────────────────────────────────────────────────────

function renderScript(data) {
  const outputEl = $('script-output');
  if (outputEl) outputEl.textContent = data.script || '';

  const badge = $('word-count-badge');
  if (badge) {
    badge.textContent = `${data.word_count || 0} words · ~${data.estimated_minutes || 0} min`;
  }

  showEl('script-section');
  hideEl('teaser-section');

  const ss = $('script-section');
  if (ss) ss.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── Copy to clipboard ────────────────────────────────────────────────────────

async function copyScript() {
  const text = state.script;
  if (!text) return;
  try {
    await navigator.clipboard.writeText(text);
    const toast = $('copy-toast');
    if (toast) {
      toast.classList.remove('hidden');
      setTimeout(() => toast.classList.add('hidden'), 2500);
    }
  } catch (err) {
    showError('Could not copy to clipboard. Please select and copy manually.');
  }
}

// ── Download .txt ────────────────────────────────────────────────────────────

function downloadScript() {
  const text = state.script;
  if (!text) return;
  const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'scriptdrop-script.txt';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

// ── Reset form ───────────────────────────────────────────────────────────────

function resetForm() {
  hideEl('teaser-section');
  hideEl('script-section');
  hideEl('loading-spinner');
  hideError();
  showEl('input-form-section');
  state.script = '';
  const ki = $('license-key-input');
  if (ki) ki.value = '';
  const topic = $('topic');
  if (topic) topic.focus();
}
