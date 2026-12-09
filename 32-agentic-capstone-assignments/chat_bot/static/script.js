const chatWindow = document.getElementById("chatWindow");
const chatBubble = document.getElementById("chatBubble");
const openChatHero = document.getElementById("openChatHero");
const closeChat = document.getElementById("closeChat");
const resetChat = document.getElementById("resetChat");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");
const suggestions = document.getElementById("suggestions");
const agentStatus = document.getElementById("agentStatus");

function openChat() {
    chatWindow.classList.add("open");
    chatWindow.setAttribute("aria-hidden", "false");
    chatBubble.setAttribute("aria-expanded", "true");
    setTimeout(() => messageInput.focus(), 100);
}

function closeChatWindow() {
    chatWindow.classList.remove("open");
    chatWindow.setAttribute("aria-hidden", "true");
    chatBubble.setAttribute("aria-expanded", "false");
}

function escapeHtml(text) {
    const element = document.createElement("div");
    element.textContent = text;
    return element.innerHTML;
}

function formatMessage(text) {
    return escapeHtml(text)
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\n/g, "<br>");
}

function appendMessage(role, content) {
    const wrapper = document.createElement("div");
    wrapper.className = `message ${role === "user" ? "user-message" : "assistant-message"}`;
    if (role === "assistant") {
        wrapper.innerHTML = `
            <div class="message-avatar">C</div>
            <div class="message-content">${formatMessage(content)}</div>`;
    } else {
        wrapper.innerHTML = `<div class="message-content">${escapeHtml(content)}</div>`;
    }
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function appendTyping() {
    const wrapper = document.createElement("div");
    wrapper.className = "message assistant-message";
    wrapper.id = "typingIndicator";
    wrapper.innerHTML = `
        <div class="message-avatar">C</div>
        <div class="message-content typing"><i></i><i></i><i></i></div>`;
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function sendMessage(message) {
    appendMessage("user", message);
    appendTyping();
    sendButton.disabled = true;
    messageInput.disabled = true;
    suggestions.style.display = "none";

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });
        const data = await response.json();
        document.getElementById("typingIndicator")?.remove();
        if (!response.ok) {
            throw new Error(data.error || "Could not process the request.");
        }
        if (agentStatus) {
            agentStatus.textContent = data.agent_status || "Cyber assistant online";
        }
        appendMessage("assistant", data.answer);
    } catch (error) {
        document.getElementById("typingIndicator")?.remove();
        appendMessage("assistant", `I could not complete that request. ${error.message}`);
    } finally {
        sendButton.disabled = false;
        messageInput.disabled = false;
        messageInput.focus();
    }
}

chatBubble.addEventListener("click", () => {
    chatWindow.classList.contains("open") ? closeChatWindow() : openChat();
});
openChatHero.addEventListener("click", openChat);
closeChat.addEventListener("click", closeChatWindow);

chatForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const message = messageInput.value.trim();
    if (!message) return;
    messageInput.value = "";
    sendMessage(message);
});

resetChat.addEventListener("click", async () => {
    await fetch("/api/reset", { method: "POST" });
    chatMessages.innerHTML = `
        <div class="message assistant-message">
            <div class="message-avatar">C</div>
            <div class="message-content">Conversation reset. What security topic should we explore?</div>
        </div>`;
    suggestions.style.display = "flex";
});

suggestions.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-message]");
    if (button) sendMessage(button.dataset.message);
});
