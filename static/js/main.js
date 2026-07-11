// ═══════════════════════════════════════════════
//  Ayurgrama 3.0 — Main JS
// ═══════════════════════════════════════════════

// ── Flash message auto-dismiss ──────────────────
document.querySelectorAll('.alert').forEach(el => {
  setTimeout(() => {
    el.style.transition = 'opacity 0.4s ease';
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 400);
  }, 5000);
});

// ── Sidebar mobile toggle ───────────────────────
const sidebar = document.getElementById('sidebar');
const sidebarToggle = document.getElementById('sidebarToggle');

if (sidebarToggle) {
  sidebarToggle.style.display = 'flex';
  sidebarToggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });

  // Close on outside click
  document.addEventListener('click', e => {
    if (sidebar.classList.contains('open') &&
        !sidebar.contains(e.target) &&
        !sidebarToggle.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
}

// ── Multi-value checkboxes → hidden field ───────
// Converts multiple checkboxes with the same name into
// a comma-separated value before form submission
// (For colour, lesions, dosha_involvement)
function setupMultiCheckboxes(form) {
  const multiNames = ['colour', 'lesions', 'dosha_involvement'];
  form.addEventListener('submit', () => {
    multiNames.forEach(name => {
      const checked = [...form.querySelectorAll(`input[type=checkbox][name="${name}"]:checked`)]
        .map(cb => cb.value);
      // Remove checkboxes, replace with hidden
      form.querySelectorAll(`input[type=checkbox][name="${name}"]`).forEach(cb => cb.disabled = true);
      if (checked.length > 0) {
        const hidden = document.createElement('input');
        hidden.type = 'hidden';
        hidden.name = name;
        hidden.value = checked.join(',');
        form.appendChild(hidden);
      }
    });
  });
}

// ── Auto-save Draft ─────────────────────────────
let autoSaveTimer = null;
const AUTO_SAVE_INTERVAL = 90000; // 90 seconds

function initAutoSave(form) {
  const aid = window.ASSESSMENT_ID;
  const atype = window.ASSESSMENT_TYPE;
  if (!aid || !atype) return;

  const statusEl = document.getElementById('autosaveStatus');

  function collectFormData() {
    const data = {};
    const fd = new FormData(form);
    for (const [key, val] of fd.entries()) {
      if (data[key]) {
        // already exists — make array or append
        if (Array.isArray(data[key])) {
          data[key].push(val);
        } else {
          data[key] = [data[key], val];
        }
      } else {
        data[key] = val;
      }
    }
    // Flatten multi-value to comma string
    ['colour', 'lesions', 'dosha_involvement'].forEach(k => {
      if (Array.isArray(data[k])) {
        data[k] = data[k].join(',');
      }
    });
    return data;
  }

  function doAutoSave() {
    if (statusEl) statusEl.textContent = 'Auto-saving...';
    fetch(`/assessments/autosave/${atype}/${aid}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(collectFormData())
    })
    .then(r => r.json())
    .then(data => {
      if (data.ok) {
        if (statusEl) statusEl.textContent = `Auto-saved at ${data.updated_at}`;
      } else {
        if (statusEl) statusEl.textContent = 'Auto-save failed';
      }
    })
    .catch(() => {
      if (statusEl) statusEl.textContent = 'Auto-save failed';
    });
  }

  // Schedule auto-save
  autoSaveTimer = setInterval(doAutoSave, AUTO_SAVE_INTERVAL);

  // Also auto-save on form field change (debounced, 5 seconds after last change)
  let changeTimer = null;
  form.addEventListener('change', () => {
    clearTimeout(changeTimer);
    changeTimer = setTimeout(doAutoSave, 5000);
  });
}

// ── Smooth radio/checkbox interactions ──────────
function initCheckItems() {
  document.querySelectorAll('.check-item').forEach(item => {
    item.addEventListener('mousedown', e => {
      item.style.transform = 'scale(0.97)';
    });
    item.addEventListener('mouseup', () => {
      item.style.transform = '';
    });
  });
}

// ── Phone number formatter ───────────────────────
function initPhoneFields() {
  document.querySelectorAll('input[type=tel]').forEach(input => {
    input.addEventListener('input', () => {
      input.value = input.value.replace(/[^0-9+\-\s]/g, '');
    });
  });
}

// ── Confirm before leaving unsaved form ─────────
function initFormDirtyWarn(form) {
  let isDirty = false;
  form.addEventListener('change', () => { isDirty = true; });
  form.addEventListener('submit', () => { isDirty = false; });
  window.addEventListener('beforeunload', e => {
    if (isDirty) {
      e.preventDefault();
      e.returnValue = '';
    }
  });
}

// ── Init ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('assessmentForm');
  if (form) {
    setupMultiCheckboxes(form);
    initAutoSave(form);
    initFormDirtyWarn(form);
  }
  initCheckItems();
  initPhoneFields();
});
