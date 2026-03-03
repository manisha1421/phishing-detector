// ─── Tooltip element ───────────────────────────────────────────────
const tooltip = document.createElement('div');
tooltip.className = 'ph-link-tooltip';
tooltip.style.display = 'none';
document.body.appendChild(tooltip);

// ─── Check URL via backend ─────────────────────────────────────────
async function checkURL(url) {
  try {
    const res = await fetch('http://127.0.0.1:5000/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });
    return await res.json();
  } catch (e) {
    return null;
  }
}

// ─── Remove any existing popup ─────────────────────────────────────
function removePopup() {
  const overlay = document.getElementById('phishing-overlay');
  const popup   = document.getElementById('phishing-popup');
  const safePopup = document.getElementById('phishing-safe-popup');
  if (overlay)    overlay.remove();
  if (popup)      popup.remove();
  if (safePopup)  safePopup.remove();
}

// ─── Show PHISHING warning popup ──────────────────────────────────
function showPhishingPopup(data, originalHref, event) {
  removePopup();

  // Dark overlay
  const overlay = document.createElement('div');
  overlay.id = 'phishing-overlay';
  document.body.appendChild(overlay);

  // Popup box
  const popup = document.createElement('div');
  popup.id = 'phishing-popup';
  popup.innerHTML = `
    <div class="ph-icon">⚠️</div>
    <div class="ph-title-danger">PHISHING LINK DETECTED!</div>
    <div class="ph-desc">This link leads to a <strong style="color:#FF4444">phishing website</strong>.<br>Your data may be stolen!</div>
    <div class="ph-url">${originalHref}</div>
    <div class="ph-stats">
      <div class="ph-stat">
        <div class="ph-stat-val">${data.probability}%</div>
        <div class="ph-stat-label">Phishing Probability</div>
      </div>
      <div class="ph-stat">
        <div class="ph-stat-val">${data.risk_level}</div>
        <div class="ph-stat-label">Risk Level</div>
      </div>
    </div>
    <div class="ph-buttons">
      <button class="ph-btn-back" id="ph-go-back">🔙 Don't Open (Safe)</button>
      <button class="ph-btn-proceed" id="ph-proceed">⚠️ Open Anyway</button>
    </div>
    <div class="ph-footer">🛡️ Detected by Cyber Safety ML Phishing Detector</div>
  `;
  document.body.appendChild(popup);

  // Button actions
  document.getElementById('ph-go-back').onclick = () => removePopup();
  document.getElementById('ph-proceed').onclick = () => {
    removePopup();
    window.open(originalHref, '_blank');
  };
  overlay.onclick = () => removePopup();
}

// ─── Show SAFE popup ──────────────────────────────────────────────
function showSafePopup(data, originalHref) {
  removePopup();

  const overlay = document.createElement('div');
  overlay.id = 'phishing-overlay';
  overlay.style.background = 'rgba(0,0,0,0.7)';
  document.body.appendChild(overlay);

  const popup = document.createElement('div');
  popup.id = 'phishing-safe-popup';
  popup.innerHTML = `
    <div class="ph-icon">✅</div>
    <div class="ph-title-safe">SAFE LINK!</div>
    <div class="ph-desc">This link appears to be <strong style="color:#00CC66">legitimate</strong>.<br>Opening in new tab...</div>
    <div class="ph-url-safe">${originalHref}</div>
    <div class="ph-stats">
      <div class="ph-stat-safe">
        <div class="ph-stat-val-safe">${data.probability}%</div>
        <div class="ph-stat-label">Phishing Probability</div>
      </div>
      <div class="ph-stat-safe">
        <div class="ph-stat-val-safe">${data.risk_level}</div>
        <div class="ph-stat-label">Risk Level</div>
      </div>
    </div>
    <div class="ph-buttons">
      <button class="ph-btn-ok" id="ph-ok">✅ Open Link</button>
      <button class="ph-btn-proceed" id="ph-cancel" style="color:#8b949e; border-color:#8b949e;">Cancel</button>
    </div>
    <div class="ph-footer">🛡️ Verified by Cyber Safety ML Phishing Detector</div>
  `;
  document.body.appendChild(popup);

  document.getElementById('ph-ok').onclick = () => {
    removePopup();
    window.open(originalHref, '_blank');
  };
  document.getElementById('ph-cancel').onclick = () => removePopup();
  overlay.onclick = () => removePopup();
}

// ─── Show checking popup (loading state) ─────────────────────────
function showCheckingPopup(href) {
  removePopup();

  const overlay = document.createElement('div');
  overlay.id = 'phishing-overlay';
  document.body.appendChild(overlay);

  const popup = document.createElement('div');
  popup.id = 'phishing-popup';
  popup.innerHTML = `
    <div class="ph-icon">🔍</div>
    <div class="ph-title-danger" style="color:#58a6ff">Checking Link Safety...</div>
    <div class="ph-url">${href}</div>
    <div class="ph-checking">⏳ Analyzing URL with ML model...</div>
    <div class="ph-footer">🛡️ Cyber Safety ML Phishing Detector</div>
  `;
  document.body.appendChild(popup);
}

// ─── Handle link clicks ───────────────────────────────────────────
async function handleLinkClick(e) {
  const anchor = e.target.closest('a');
  if (!anchor) return;

  const href = anchor.href;
  if (!href || href.startsWith('javascript:') || href.startsWith('mailto:') || href === '#') return;

  // Skip internal links on same domain
  if (href.startsWith(window.location.origin)) return;

  e.preventDefault();
  e.stopPropagation();

  // Show checking popup
  showCheckingPopup(href);

  // Check URL
  const data = await checkURL(href);

  if (!data) {
    // Backend not running — just open the link
    removePopup();
    window.open(href, '_blank');
    return;
  }

  if (data.prediction === 'Phishing') {
    showPhishingPopup(data, href, e);
  } else {
    showSafePopup(data, href);
  }
}

// ─── Hover tooltip on links ───────────────────────────────────────
document.addEventListener('mouseover', (e) => {
  const anchor = e.target.closest('a');
  if (!anchor || !anchor.href) return;

  tooltip.textContent = '🔍 Checking safety...';
  tooltip.style.display = 'block';
  tooltip.style.left = (e.pageX + 10) + 'px';
  tooltip.style.top  = (e.pageY + 10) + 'px';
});

document.addEventListener('mousemove', (e) => {
  tooltip.style.left = (e.pageX + 10) + 'px';
  tooltip.style.top  = (e.pageY + 10) + 'px';
});

document.addEventListener('mouseout', (e) => {
  const anchor = e.target.closest('a');
  if (anchor) tooltip.style.display = 'none';
});

// ─── Attach click listener ────────────────────────────────────────
document.addEventListener('click', handleLinkClick, true);