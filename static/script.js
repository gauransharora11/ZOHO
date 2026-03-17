/**
 * AI Customer Support Agent — Frontend Logic
 */

// ─── State ──────────────────────────────────────────────────────────────────
let tickets = [];
let activeTicketId = null;

// ─── DOM Elements ───────────────────────────────────────────────────────────
const ticketForm = document.getElementById('ticket-form');
const submitBtn = document.getElementById('submit-btn');
const btnText = document.getElementById('btn-text');
const btnSpinner = document.getElementById('btn-spinner');
const responseArea = document.getElementById('response-area');
const ticketList = document.getElementById('ticket-list');
const emptyState = document.getElementById('empty-state');
const welcomeState = document.getElementById('welcome-state');

const statTotal = document.getElementById('stat-total');
const statResolved = document.getElementById('stat-resolved');
const statEscalated = document.getElementById('stat-escalated');

// ─── Form Submit ────────────────────────────────────────────────────────────
ticketForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const userName = document.getElementById('user-name').value.trim();
    const subject = document.getElementById('ticket-subject').value.trim();
    const description = document.getElementById('ticket-description').value.trim();

    if (!subject) return;

    // Show loading
    setLoading(true);

    try {
        const res = await fetch('/api/tickets', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_name: userName,
                subject: subject,
                description: description
            })
        });

        const ticket = await res.json();
        tickets.unshift(ticket);
        activeTicketId = ticket.id;

        // Update UI
        renderTicketList();
        renderResponse(ticket);
        updateStats();

        // Clear form
        document.getElementById('ticket-subject').value = '';
        document.getElementById('ticket-description').value = '';

    } catch (err) {
        console.error('Error submitting ticket:', err);
        showError('Failed to process ticket. Please try again.');
    } finally {
        setLoading(false);
    }
});

// ─── Render Ticket List ─────────────────────────────────────────────────────
function renderTicketList() {
    if (tickets.length === 0) {
        emptyState.style.display = 'flex';
        return;
    }

    emptyState.style.display = 'none';

    // Remove existing items (keep empty state)
    const existingItems = ticketList.querySelectorAll('.ticket-item');
    existingItems.forEach(item => item.remove());

    tickets.forEach(ticket => {
        const item = document.createElement('div');
        item.className = `ticket-item ${ticket.id === activeTicketId ? 'active' : ''}`;
        item.setAttribute('data-urgency', ticket.urgency);
        item.onclick = () => {
            activeTicketId = ticket.id;
            renderResponse(ticket);
            renderTicketList();
        };

        item.innerHTML = `
            <div class="ticket-item-header">
                <span class="ticket-item-id">#${ticket.id}</span>
                <span class="ticket-item-time">${ticket.created_at}</span>
            </div>
            <div class="ticket-item-subject">${escapeHtml(ticket.subject || 'No Subject')}</div>
            <div class="ticket-item-badges">
                <span class="badge badge-category" data-cat="${ticket.category}">${ticket.category}</span>
                <span class="badge badge-urgency" data-urgency="${ticket.urgency}">${ticket.urgency}</span>
            </div>
        `;

        ticketList.appendChild(item);
    });
}

// ─── Render Response ────────────────────────────────────────────────────────
function renderResponse(ticket) {
    if (welcomeState) {
        welcomeState.style.display = 'none';
    }

    const statusIcon = ticket.is_escalated ? '⚠️' : '✅';
    const statusLabel = ticket.is_escalated ? 'Escalated' : 'Resolved';
    const statusClass = ticket.is_escalated ? 'escalated' : 'resolved';

    responseArea.innerHTML = `
        <div class="response-card">
            <div class="response-header">
                <div class="response-header-left">
                    <h3>${statusIcon} AI Response — #${ticket.id}</h3>
                </div>
                <div class="response-badges">
                    <span class="badge badge-category" data-cat="${ticket.category}">${ticket.category}</span>
                    <span class="badge badge-urgency" data-urgency="${ticket.urgency}">${ticket.urgency} urgency</span>
                    <span class="badge badge-status" data-status="${statusClass}">${statusLabel}</span>
                </div>
            </div>
            <div class="response-body">
                <div class="response-text" id="response-text"></div>
            </div>
            <div class="response-meta">
                <span>🎫 Subject: ${escapeHtml(ticket.subject || 'N/A')}</span>
                <span>🕐 Processed: ${ticket.created_at}</span>
            </div>
        </div>
    `;

    // Typewriter effect
    typewriterEffect(document.getElementById('response-text'), ticket.response);
}

// ─── Typewriter Effect ──────────────────────────────────────────────────────
function typewriterEffect(element, text) {
    let i = 0;
    const speed = 8; // ms per character

    element.textContent = '';

    function type() {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
            setTimeout(type, speed);
        }
    }

    type();
}

// ─── Update Stats ───────────────────────────────────────────────────────────
function updateStats() {
    const total = tickets.length;
    const resolved = tickets.filter(t => t.status === 'resolved').length;
    const escalated = tickets.filter(t => t.status === 'escalated').length;

    animateNumber(statTotal, total);
    animateNumber(statResolved, resolved);
    animateNumber(statEscalated, escalated);
}

function animateNumber(element, target) {
    const current = parseInt(element.textContent) || 0;
    if (current === target) return;

    const duration = 400;
    const start = performance.now();

    function update(now) {
        const elapsed = now - start;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
        element.textContent = Math.round(current + (target - current) * eased);

        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }

    requestAnimationFrame(update);
}

// ─── Loading State ──────────────────────────────────────────────────────────
function setLoading(loading) {
    if (loading) {
        submitBtn.classList.add('loading');
        btnText.textContent = 'Processing...';
        btnSpinner.style.display = 'block';
    } else {
        submitBtn.classList.remove('loading');
        btnText.textContent = '⚡ Process with AI Agent';
        btnSpinner.style.display = 'none';
    }
}

// ─── Error Display ──────────────────────────────────────────────────────────
function showError(message) {
    responseArea.innerHTML = `
        <div class="response-card" style="border-color: rgba(239, 68, 68, 0.3);">
            <div class="response-body">
                <div class="response-text" style="color: var(--accent-red);">❌ ${escapeHtml(message)}</div>
            </div>
        </div>
    `;
}

// ─── Utility ────────────────────────────────────────────────────────────────
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
