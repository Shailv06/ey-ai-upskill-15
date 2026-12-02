const chatBubble = document.getElementById("chatBubble");
const chatWindow = document.getElementById("chatWindow");
const openChatHero = document.getElementById("openChatHero");
const closeChat = document.getElementById("closeChat");
const resetChat = document.getElementById("resetChat");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");

function openChat() {
    chatWindow.classList.add("open");
    chatWindow.setAttribute("aria-hidden", "false");
    chatBubble.setAttribute("aria-expanded", "true");
    chatBubble.classList.add("hidden");
    setTimeout(() => messageInput.focus(), 250);
}

function closeChatWindow() {
    chatWindow.classList.remove("open");
    chatWindow.setAttribute("aria-hidden", "true");
    chatBubble.setAttribute("aria-expanded", "false");
    chatBubble.classList.remove("hidden");
}

function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value;
    return element.innerHTML;
}

function appendMessage(role, text) {
    const message = document.createElement("div");
    message.className = `message ${role === "user" ? "user-message" : "assistant-message"}`;

    if (role === "assistant") {
        message.innerHTML = `<div class="message-avatar">✦</div><div class="message-content">${escapeHtml(text)}</div>`;
    } else {
        message.innerHTML = `<div class="message-content">${escapeHtml(text)}</div>`;
    }

    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTyping() {
    const typing = document.createElement("div");
    typing.className = "message assistant-message typing-message";
    typing.innerHTML = `
        <div class="message-avatar">✦</div>
        <div class="message-content typing">
            <span></span><span></span><span></span>
        </div>`;
    chatMessages.appendChild(typing);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return typing;
}

chatBubble.addEventListener("click", openChat);
openChatHero.addEventListener("click", openChat);
closeChat.addEventListener("click", closeChatWindow);

chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = messageInput.value.trim();
    if (!message) return;

    appendMessage("user", message);
    messageInput.value = "";
    messageInput.disabled = true;
    sendButton.disabled = true;

    const typing = showTyping();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({message})
        });
        const data = await response.json();

        typing.remove();
        if (!response.ok) {
            appendMessage("assistant", data.error || "Something went wrong.");
        } else {
            appendMessage("assistant", data.reply);
        }
    } catch (error) {
        typing.remove();
        appendMessage("assistant", "I could not connect. Please try again.");
    } finally {
        messageInput.disabled = false;
        sendButton.disabled = false;
        messageInput.focus();
    }
});

resetChat.addEventListener("click", async () => {
    resetChat.disabled = true;
    try {
        const response = await fetch("/reset", {method: "POST"});
        if (!response.ok) throw new Error("Reset failed");

        chatMessages.innerHTML = `
            <div class="message assistant-message">
                <div class="message-avatar">✦</div>
                <div class="message-content">Conversation reset. How can I help?</div>
            </div>`;
    } catch (error) {
        appendMessage("assistant", "The conversation could not be reset.");
    } finally {
        resetChat.disabled = false;
    }
});
