document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chat-send-form");
    const chatInput = document.getElementById("chat-input-field");
    const chatMessagesContainer = document.getElementById("chat-messages-container");
    const receiverId = document.getElementById("receiver-id-val") ? document.getElementById("receiver-id-val").value : null;

    if (!chatMessagesContainer) return;

    // Helper: Scroll chat workspace to bottom on page load or new message
    scrollChatToBottom();

    function scrollChatToBottom() {
        chatMessagesContainer.scrollTop = chatMessagesContainer.scrollHeight;
    }

    function getCookie(name) {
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
    }

    // Handle AJAX Message Submission
    if (chatForm) {
        chatForm.addEventListener("submit", (e) => {
            e.preventDefault();
            const text = chatInput.value.trim();
            if (!text || !receiverId) return;

            const csrfToken = getCookie("csrftoken");
            
            fetch("/messages/send/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken,
                    "X-Requested-With": "XMLHttpRequest"
                },
                body: JSON.stringify({
                    receiver_id: receiverId,
                    text: text
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    chatInput.value = "";
                    
                    // Remove empty prompt if exists
                    const prompt = document.getElementById("empty-chat-prompt");
                    if (prompt) prompt.remove();

                    // Create new sent bubble
                    const bubble = document.createElement("div");
                    bubble.className = "message-bubble-wrapper sent";
                    bubble.id = `msg-${data.message_id}`;
                    bubble.innerHTML = `
                        <div class="message-bubble-content">
                            <div class="bubble-text">${escapeHTML(data.text)}</div>
                            <span class="bubble-timestamp">${data.created_at}</span>
                        </div>
                    `;
                    chatMessagesContainer.appendChild(bubble);
                    scrollChatToBottom();
                } else {
                    console.error("Failed to send message:", data.error);
                }
            })
            .catch(err => console.error("Error sending message:", err));
        });
    }

    // Long Polling for receiving live messages
    if (receiverId) {
        setInterval(() => {
            fetch(`/messages/get/${receiverId}/`, {
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                }
            })
            .then(res => res.json())
            .then(data => {
                if (data.messages && data.messages.length > 0) {
                    // Remove empty prompt if exists
                    const prompt = document.getElementById("empty-chat-prompt");
                    if (prompt) prompt.remove();

                    data.messages.forEach(msg => {
                        // Check if message is already rendered to prevent duplicates
                        if (document.getElementById(`msg-${msg.id}`)) return;

                        const bubble = document.createElement("div");
                        bubble.className = "message-bubble-wrapper received";
                        bubble.id = `msg-${msg.id}`;
                        bubble.innerHTML = `
                            <img src="${msg.avatar_url}" alt="Avatar" class="avatar-xs chat-bubble-avatar">
                            <div class="message-bubble-content">
                                <div class="bubble-text">${escapeHTML(msg.text)}</div>
                                <span class="bubble-timestamp">${msg.created_at}</span>
                            </div>
                        `;
                        chatMessagesContainer.appendChild(bubble);
                    });
                    scrollChatToBottom();
                }
            })
            .catch(err => console.error("Error polling messages:", err));
        }, 2500); // Poll every 2.5 seconds
    }

    // Prevent HTML injections in chats
    function escapeHTML(str) {
        return str
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
});
