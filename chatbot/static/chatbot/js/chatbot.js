const chatForm = document.getElementById('chatForm');
const userMessageInput = document.getElementById('userMessage');
const chatMessages = document.getElementById('chatMessages');

function appendMessage(text, sender) {
    const div = document.createElement('div');
    div.className = `message ${sender}-message`;
    div.textContent = text;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

if (chatForm) {
    document.querySelectorAll('.suggestion-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            userMessageInput.value = btn.textContent.trim();
            userMessageInput.focus();
        });
    });

    chatForm.addEventListener('submit', async function (e) {
        e.preventDefault();
        const message = userMessageInput.value.trim();
        if (!message) return;

        appendMessage(message, 'user');
        userMessageInput.value = '';

        try {
            // Get CSRF token
            const getCookie = (name) => {
                let cookieValue = null;
                if (document.cookie && document.cookie !== '') {
                    const cookies = document.cookie.split(';');
                    for (let i = 0; i < cookies.length; i++) {
                        const cookie = cookies[i].trim();
                        if (cookie.substring(0, name.length + 1) === (name + '=')) {
                            cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                            break;
                        }
                    }
                }
                return cookieValue;
            };
            const csrftoken = getCookie('csrftoken');

            const response = await fetch('/api/chat/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': csrftoken
                },
                body: JSON.stringify({ message })
            });

            const data = await response.json();
            appendMessage(data.reply || 'Sorry, something went wrong.', 'bot');
        } catch (error) {
            appendMessage('Unable to reach the server right now.', 'bot');
        }
    });
}
