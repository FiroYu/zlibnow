// JS is available: lift the no-js fallback (FAQ answers force-expanded
// via CSS) back to collapsed accordion behavior.
document.documentElement.classList.remove('no-js');

// Announce short status text to screen readers via a polite live region.
// The region is created on first use; visual button state alone is not
// announced by screen readers.
function announceCopyStatus(text) {
    var live = document.getElementById('copy-live-region');
    if (!live) {
        live = document.createElement('div');
        live.id = 'copy-live-region';
        live.className = 'visually-hidden';
        live.setAttribute('aria-live', 'polite');
        document.body.appendChild(live);
    }
    live.textContent = text;
}

// FAQ Accordion
// JS animates the open/close, then lifts the max-height cap entirely so long
// localized answers (and later reflows: resize, font swap) are never clipped;
// the CSS fallback (600px) only applies without JS.
document.querySelectorAll('.faq-question').forEach(function(q) {
    function toggleFaq() {
        var item = q.parentElement;
        var answer = item.querySelector('.faq-answer');
        if (!answer) return;
        if (item.classList.contains('active')) {
            // Collapse: pin the real current height first (the cap may have
            // been lifted to 'none'), then animate back to 0.
            answer.style.maxHeight = answer.getBoundingClientRect().height + 'px';
            void answer.offsetHeight;
            item.classList.remove('active');
            q.setAttribute('aria-expanded', 'false');
            answer.style.maxHeight = '0';
        } else {
            item.classList.add('active');
            q.setAttribute('aria-expanded', 'true');
            // scrollHeight misses the vertical padding that is still animating
            // up from 0, so pad the cap; once fully open, remove it entirely.
            answer.style.maxHeight = answer.scrollHeight + 48 + 'px';
            answer.addEventListener('transitionend', function open(e) {
                if (e.propertyName !== 'max-height') return;
                answer.removeEventListener('transitionend', open);
                if (item.classList.contains('active')) {
                    answer.style.maxHeight = 'none';
                }
            });
        }
    }
    q.addEventListener('click', toggleFaq);
    q.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            toggleFaq();
        }
    });
});

// Copy buttons (Tor onion links)
(function initCopyButtons() {
    function copyText(text) {
        if (navigator.clipboard && window.isSecureContext) {
            return navigator.clipboard.writeText(text);
        }
        // Fallback for non-secure contexts / older browsers
        return new Promise(function(resolve, reject) {
            var ta = document.createElement('textarea');
            ta.value = text;
            ta.setAttribute('readonly', '');
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            try {
                document.execCommand('copy') ? resolve() : reject(new Error('copy failed'));
            } catch (err) {
                reject(err);
            } finally {
                document.body.removeChild(ta);
            }
        });
    }

    document.querySelectorAll('.copy-btn').forEach(function(btn) {
        btn.addEventListener('click', function() {
            copyText(btn.getAttribute('data-copy')).then(function() {
                var original = btn.textContent;
                announceCopyStatus(btn.getAttribute('data-copied') || 'Copied');
                btn.textContent = btn.getAttribute('data-copied') || '✓';
                btn.classList.add('copied');
                btn.disabled = true;
                setTimeout(function() {
                    btn.textContent = original;
                    btn.classList.remove('copied');
                    btn.disabled = false;
                }, 1600);
            }).catch(function() {
                announceCopyStatus('Copy failed');
                // Last resort: pre-select the URL text so the user can copy
                // manually. The first child is the URL text node; selecting
                // the whole anchor would include the "Backup" tag span and
                // produce an unusable string.
                var link = btn.parentElement.querySelector('.tor-link');
                if (link && link.firstChild && window.getSelection) {
                    var range = document.createRange();
                    range.selectNodeContents(link.firstChild);
                    var sel = window.getSelection();
                    sel.removeAllRanges();
                    sel.addRange(range);
                }
            });
        });
    });
})();

// WeChat Browser Detection
(function detectWeChat() {
    var ua = navigator.userAgent.toLowerCase();
    var isWeChat = ua.indexOf('micromessenger') !== -1;
    if (!isWeChat) return;

    var overlay = document.getElementById('wechatOverlay');
    var closeBtn = document.getElementById('wechatClose');
    if (!overlay || !closeBtn) return;

    // Don't re-show within the same browsing session once dismissed
    try {
        if (sessionStorage.getItem('zlibnow_wechat_dismissed')) return;
    } catch (e) { /* storage unavailable — show overlay as before */ }

    var lastFocused = document.activeElement;
    var container = document.querySelector('.container');
    if (container) container.setAttribute('inert', '');

    overlay.classList.add('active');
    closeBtn.focus();

    // Modal dialog focus discipline: keep Tab focus inside the overlay
    // while it is open (dialog is marked role=dialog aria-modal=true).
    function trapFocus(e) {
        if (e.key !== 'Tab') return;
        var focusables = overlay.querySelectorAll('button, [href]');
        if (!focusables.length) return;
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) {
            e.preventDefault();
            last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
            e.preventDefault();
            first.focus();
        }
    }

    function dismiss() {
        overlay.classList.remove('active');
        if (container) container.removeAttribute('inert');
        document.removeEventListener('keydown', trapFocus, true);
        if (lastFocused && lastFocused.focus) lastFocused.focus();
        try {
            sessionStorage.setItem('zlibnow_wechat_dismissed', '1');
        } catch (e) { /* ignore */ }
    }

    document.addEventListener('keydown', trapFocus, true);
    closeBtn.addEventListener('click', dismiss);
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && overlay.classList.contains('active')) dismiss();
    });
})();

// Language switcher: the inline onchange handler was removed for CSP
// (script-src without 'unsafe-inline' blocks inline event attributes).
document.querySelectorAll('.lang-switcher select').forEach(function(sel) {
    sel.addEventListener('change', function() {
        location.href = sel.value;
    });
});

// FAQ accessibility: pair each question with its answer region so screen
// readers announce the controlled element (aria-controls) and the region
// carries the question as its accessible name.
document.querySelectorAll('.faq-item').forEach(function(item, i) {
    var q = item.querySelector('.faq-question');
    var a = item.querySelector('.faq-answer');
    if (!q || !a) return;
    if (!a.id) a.id = 'faq-a-' + (i + 1);
    q.setAttribute('aria-controls', a.id);
    var label = (q.textContent || '').trim().slice(0, 80);
    if (label) a.setAttribute('aria-label', label);
});
