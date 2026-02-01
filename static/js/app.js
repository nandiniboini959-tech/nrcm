document.addEventListener('DOMContentLoaded', () => {
    // --- Learn/Chat Logic ---
    const chatBox = document.getElementById('chat-box');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const difficultySelect = document.getElementById('difficulty');
    const languageSelect = document.getElementById('language');

    const fileUpload = document.getElementById('file-upload');
    const summaryBtn = document.getElementById('summary-btn');

    if (fileUpload) {
        fileUpload.addEventListener('change', async (e) => {
            const formData = new FormData();
            formData.append('file', e.target.files[0]);

            appendMessage("Uploading document...", 'user-msg');
            const res = await fetch('/api/upload', { method: 'POST', body: formData });
            const data = await res.json();
            appendMessage(data.message || data.error, 'ai-msg');
        });
    }

    if (summaryBtn) {
        summaryBtn.addEventListener('click', async () => {
            appendMessage("Summarize the document.", 'user-msg');
            const res = await fetch('/api/summary', { method: 'POST' });
            const data = await res.json();
            appendMessage(data.text, 'ai-msg');
        });
    }

    if (sendBtn && userInput) {
        sendBtn.addEventListener('click', sendMessage);
        userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
    }

    async function sendMessage() {
        const text = userInput.value.trim();
        if (!text) return;

        // Add user message
        appendMessage(text, 'user-msg');
        userInput.value = '';

        // Show loading or typing indicator (optional simplified version)
        const loadingId = appendMessage('...', 'ai-msg', true);

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: text,
                    difficulty: difficultySelect.value,
                    language: languageSelect ? languageSelect.value : 'en'
                })
            });
            const data = await response.json();

            // Remove loading and add actual response
            document.getElementById(loadingId).remove();

            // Format response (simple newline to break conversion)
            const formattedText = data.text.replace(/\n\n/g, '<br><br>');
            const msgDiv = document.createElement('div');
            msgDiv.className = 'message ai-msg fade-in';
            msgDiv.innerHTML = formattedText; // Use innerHTML for formatting
            chatBox.appendChild(msgDiv);
            chatBox.scrollTop = chatBox.scrollHeight;

        } catch (error) {
            console.error('Error:', error);
            document.getElementById(loadingId).innerText = "Sorry, I encountered an error.";
        }
    }

    function appendMessage(text, className, isTemp = false) {
        const div = document.createElement('div');
        div.className = `message ${className} fade-in`;
        div.innerText = text;
        if (isTemp) div.id = 'temp-' + Date.now();
        chatBox.appendChild(div);
        chatBox.scrollTop = chatBox.scrollHeight; // Auto-scroll
        return div.id;
    }
});

// --- Quiz Logic ---
let currentQuiz = [];
let currentQuestionIndex = 0;
let score = 0;

async function startQuiz(topic) {
    document.getElementById('quiz-setup').style.display = 'none';

    try {
        const response = await fetch('/api/quiz/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic: topic })
        });
        currentQuiz = await response.json();

        if (currentQuiz.length > 0) {
            document.getElementById('quiz-container').style.display = 'block';
            currentQuestionIndex = 0;
            score = 0;
            showQuestion();
        } else {
            alert('Could not generate quiz for this topic.');
        }
    } catch (error) {
        console.error('Quiz Error:', error);
    }
}

function showQuestion() {
    const qData = currentQuiz[currentQuestionIndex];
    document.getElementById('q-number').innerText = currentQuestionIndex + 1;
    document.getElementById('question-text').innerText = qData.question;
    document.getElementById('score').innerText = score;

    const optsContainer = document.getElementById('options-container');
    optsContainer.innerHTML = '';

    qData.options.forEach((opt, index) => {
        const btn = document.createElement('button');
        btn.className = 'btn btn-secondary';
        btn.style.width = '100%';
        btn.style.textAlign = 'left';
        btn.innerText = opt;
        btn.onclick = () => checkAnswer(index, qData.correct);
        optsContainer.appendChild(btn);
    });
}

function checkAnswer(selected, correct) {
    if (selected === correct) {
        score++;
        // Visual feedback could go here
    }

    currentQuestionIndex++;
    if (currentQuestionIndex < currentQuiz.length) {
        showQuestion();
    } else {
        finishQuiz();
    }
}

async function finishQuiz() {
    document.getElementById('quiz-container').style.display = 'none';
    const resultDiv = document.getElementById('quiz-result');
    resultDiv.style.display = 'block';

    document.getElementById('final-score').innerText = `${score} / ${currentQuiz.length}`;

    // Update XP
    await fetch('/api/progress/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ xp: score * 10 })
    });
}
