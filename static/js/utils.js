// utils.js - Client-side enhancements for GameDVD Manager

document.addEventListener('DOMContentLoaded', function() {
    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let valid = true;
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    field.style.borderColor = '#dc3545';
                    valid = false;
                } else {
                    field.style.borderColor = '';
                }
            });
            if (!valid) {
                e.preventDefault();
                showMessage('Por favor completa todos los campos requeridos', 'error');
            }
        });
    });

    // Buy confirmation (solo formularios de compra, no de eliminar)
    const buyButtons = document.querySelectorAll('form[action="/comprar"] .btn-comprar');
    buyButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('¿Estás seguro de que quieres comprar este juego?')) {
                e.preventDefault();
            }
        });
    });

    // Search functionality for lists (generic)
    const searchInputs = document.querySelectorAll('.search-input');
    searchInputs.forEach(input => {
        input.addEventListener('input', function() {
            const filter = this.value.toLowerCase();
            const rows = document.querySelectorAll('.juego-card, .ranking-table tr, .data-table tr');
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(filter) ? '' : 'none';
            });
        });
    });
});

function showMessage(message, type = 'info') {
    const messagesDiv = document.querySelector('.flash-messages') || createFlashContainer();
    const flash = document.createElement('div');
    flash.className = `flash ${type}`;
    flash.textContent = message;
    messagesDiv.appendChild(flash);
    setTimeout(() => flash.remove(), 5000);
}

function createFlashContainer() {
    const container = document.createElement('div');
    container.className = 'flash-messages';
    document.querySelector('.container').insertBefore(container, document.querySelector('.navbar') || document.body.firstChild);
    return container;
}

// Loading spinner for forms
function showLoading(form) {
    const btn = form.querySelector('button[type="submit"]');
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Procesando...';
    btn.disabled = true;
}

// Auto-hide flash messages
const flashes = document.querySelectorAll('.flash');
flashes.forEach(flash => {
    setTimeout(() => {
        flash.style.opacity = '0';
        setTimeout(() => flash.remove(), 300);
    }, 5000);
});
