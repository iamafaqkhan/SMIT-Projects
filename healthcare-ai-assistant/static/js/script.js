
let sessionId = "session_" + Date.now();

const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const messages = document.getElementById("messages");
const welcomeScreen = document.getElementById("welcome-screen");
const sendButton = document.getElementById("send-btn");

// Format AI text safely
function formatMessage(message) {
    message = String(message);

    message = message.replace(/\\([*_\-])/g, "$1");
    message = message.replace(/\\\r?\n/g, "\n");

    let safeMessage = message.replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);

    safeMessage = safeMessage.replace(
        /\*\*(.*?)\*\*/g,
        "<strong>$1</strong>"
    );

    safeMessage = safeMessage.replace(
        /^- (.*)$/gm,
        "• $1"
    );

    return safeMessage.replace(/\n/g, "<br>");
}

// Escape HTML values
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// Scroll chat to bottom
function scrollToBottom() {
    const chatContainer = document.getElementById("chat-container");

    chatContainer.scrollTo({
        top: chatContainer.scrollHeight,
        behavior: "smooth"
    });
}

// Add chat message
function addMessage(message, sender) {
    const messageDiv = document.createElement("div");

    messageDiv.classList.add(
        "message",
        sender === "user" ? "user-message" : "bot-message"
    );

    if (sender === "bot") {
        messageDiv.innerHTML = formatMessage(message);
    } else {
        messageDiv.textContent = message;
    }

    messages.appendChild(messageDiv);

    scrollToBottom();

    return messageDiv;
}

// Display doctor cards inside chat

function addDoctorCards(doctors) {
    if (!Array.isArray(doctors) || doctors.length === 0) return;

    const container = document.createElement("div");
    container.className = "doctor-results";

    const heading = document.createElement("h6");
    heading.className = "doctor-results-heading";
    heading.textContent = "Available Doctors";

    container.appendChild(heading);

    doctors.forEach(doctor => {
        const card = document.createElement("div");
        card.className = "doctor-card";

        const name = escapeHTML(doctor.name || "Doctor");
        const specialization = escapeHTML(
            doctor.specialization || "Not specified"
        );

        const fee = Number(doctor.consultation_fee);

        card.innerHTML = `
            <div class="doctor-card-header">
                <div class="doctor-avatar">
                    <i class="bi bi-person-fill"></i>
                </div>

                <div class="doctor-info">
                    <div class="doctor-name">${name}</div>
                    <div class="doctor-specialization">
                        ${specialization}
                    </div>
                </div>
            </div>

            <div class="doctor-card-footer">
                <span>Consultation Fee</span>
                <strong>
                    ${Number.isFinite(fee)
                        ? "Rs. " + fee.toLocaleString("en-PK")
                        : "Not available"}
                </strong>
            </div>
        `;

        container.appendChild(card);
    });

    messages.appendChild(container);
    scrollToBottom();
}
// Chat form submission
chatForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) return;

    welcomeScreen.style.display = "none";

    addMessage(message, "user");

    messageInput.value = "";
    sendButton.disabled = true;

    const loadingMessage = document.createElement("div");

    loadingMessage.classList.add(
        "message",
        "bot-message",
        "loading-message"
    );

    loadingMessage.innerHTML = `
        <div class="spinner-border spinner-border-sm text-success"
             role="status">
            <span class="visually-hidden">Loading...</span>
        </div>
    `;

    messages.appendChild(loadingMessage);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        if (!response.ok) {
            throw new Error("Server returned an error.");
        }

        const data = await response.json();

        loadingMessage.remove();

        // Display AI response
        addMessage(
            data.response || "I couldn't generate a response.",
            "bot"
        );

        // Display doctor cards if returned by backend
        if (data.doctors && data.doctors.length > 0) {
            addDoctorCards(data.doctors);
        }

    } catch (error) {
        loadingMessage.remove();

        addMessage(
            "Unable to connect to the server. Please try again.",
            "bot"
        );

        console.error(error);

    } finally {
        sendButton.disabled = false;
        messageInput.focus();
    }
});

// Suggested questions
document.querySelectorAll(".suggestion-card").forEach(button => {
    button.addEventListener("click", function () {
        messageInput.value = this.dataset.message;
        chatForm.requestSubmit();
    });
});

// New conversation
document.getElementById("new-chat").addEventListener("click", function () {
    messages.innerHTML = "";

    welcomeScreen.style.display = "block";

    sessionId = "session_" + Date.now();

    messageInput.value = "";
    messageInput.focus();
});

// Sidebar navigation
function navigateToPage(page) {
    document.querySelectorAll("[data-view]").forEach(section => {
        section.style.display = "none";
    });

    document.querySelectorAll(`[data-view="${page}"]`).forEach(section => {
        section.style.display = "";
    });

    document.querySelectorAll(".nav-link[data-page]").forEach(link => {
        link.classList.remove("active");

        if (link.dataset.page === page) {
            link.classList.add("active");
        }
    });
}

// Navigation click events
document.querySelectorAll(".nav-link[data-page]").forEach(link => {
    link.addEventListener("click", function (event) {
        event.preventDefault();
        navigateToPage(this.dataset.page);
    });
});
