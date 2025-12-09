// General dashboard JavaScript functionality

document.addEventListener('DOMContentLoaded', function () {
    // Auto-dismiss messages after 5 seconds
    const messages = document.querySelectorAll('.message');
    messages.forEach(message => {
        setTimeout(() => {
            message.style.opacity = '0';
            setTimeout(() => {
                message.remove();
            }, 300);
        }, 5000);
    });

    // Add loading states to forms (except chat form which handles its own state)
    const forms = document.querySelectorAll('form:not(#chat_form)');
    forms.forEach(form => {
        form.addEventListener('submit', function (e) {
            const submitButton = this.querySelector('button[type="submit"]');
            if (submitButton && !submitButton.disabled) {
                const originalText = submitButton.innerHTML;
                submitButton.innerHTML = '<span class="btn-icon">⏳</span> Processing...';
                submitButton.disabled = true;

                // Let the form submit naturally
                // The button will re-enable when page reloads
            }
        });
    });

    // Add copy to clipboard functionality for API keys
    const copyButtons = document.querySelectorAll('[data-copy]');
    copyButtons.forEach(button => {
        button.addEventListener('click', function () {
            const text = this.dataset.copy;
            navigator.clipboard.writeText(text).then(() => {
                const originalText = this.innerHTML;
                this.innerHTML = '✓ Copied!';
                setTimeout(() => {
                    this.innerHTML = originalText;
                }, 2000);
            });
        });
    });
});
