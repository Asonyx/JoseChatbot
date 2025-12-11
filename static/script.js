const askQuestionApi = "/api/ask";
const askLLMApi = "/api/ask-llm";
const inputBar = document.getElementById("question-bar");
const welcomeSection = document.querySelector('.welcome-section');
const chatContainer = document.getElementById('chat-container');


const delay = ms => new Promise(res => setTimeout(res, ms));


// Un flag pour savoir si le chat est actif
let isChatActive = false;

let lastLoadingMessage = null;

let messageHistory = [];

/**
 * Cette fonction est appelée une seule fois.
 * Elle masque les éléments de bienvenue et affiche le conteneur du chat.
 */
function activateChatView() {
    if (welcomeSection) welcomeSection.style.display = 'none';
    if (chatContainer) chatContainer.style.display = 'flex'; // On utilise 'flex' à cause du CSS
    isChatActive = true;
}

function sendQuestion() {
    const inputText = inputBar.value.trim();
    if (inputText === "") {
        return; // Ne pas envoyer de message vide
    }

    inputBar.value = ""; // Vide la barre de recherche

    for (let requestBtn of document.getElementsByClassName("re-request")) {
        requestBtn.remove()
    }

    // Vérifie si c'est le premier message pour activer la vue chat
    if (!isChatActive) {
        activateChatView();
    }

    // Affiche la question de l'utilisateur
    addMessageToChat(inputText, 'user', false);

    // Affiche un message de chargement
    lastLoadingMessage = addMessageToChat("José réfléchit...", 'loading', false);


    // Envoie la question au serveur
    askQuestion(inputText);
}

/**
 * Ajoute une bulle de message au conteneur de chat.
 * @param {string} message - Le texte à afficher.
 * @param {string} sender - 'user' ou 'jose' (ou 'loading').
 * @param isLLM
 */
function addMessageToChat(message, sender, isLLM) {

    const messageElement = document.createElement('div');
    messageElement.classList.add('chat-message', `${sender}-message`);
    let isJose = false;
    let reRequest = null;
    if (sender === 'jose') {
        isJose = true;
        const rawHtml = marked.parse(message);
        const cleanHtml = DOMPurify.sanitize(rawHtml);
        messageElement.innerHTML = cleanHtml;
        if (!isLLM) {
            // Permet à l'utilisateur de régénéré la réponse si elle n'est pas pertinante
            reRequest = document.createElement("a");
            reRequest.classList.add('re-request');
            reRequest.text ="Cette réponse n'est pas pertinente ? Cliquer ici"
            reRequest.onclick = function () {
                reRequest.onclick = () => {}
                const messages = Array.prototype.slice.call(document.getElementById('chat-container').children)
                index = messages.indexOf(messageElement)
                if (index <= 0) return;
                question = messages[index - 1].innerHTML;
                lastAnswer = messages[index]
                lastAnswer.style.textDecoration = "line-through"
                lastLoadingMessage = addMessageToChat("José réfléchit...", 'loading', false);
                askLLM(question)
                reRequest.remove()
            }
        }


    } else {
        messageElement.textContent = message;
    }

    chatContainer.appendChild(messageElement);
    if (isJose && reRequest != null) {
        chatContainer.appendChild(reRequest);
    }
    chatContainer.scrollTop = chatContainer.scrollHeight;

    if (sender !== 'loading') {
        messageHistory.push({ message: message, sender: sender });
    }
    return messageElement;
}

async function askQuestion(question) {
    inputBar.disabled = true;
    const dataToSend = {
        question: question,
        history: messageHistory
    }
    const askMethod = {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(dataToSend)
    }

    try {
        const response = await fetch(askQuestionApi, askMethod);

        if (!response.ok) {
            throw new Error("Erreur de communication")
        }
        const blob = await response.blob();
        const text = await blob.text();
        const json = JSON.parse(text);
        if (json == null) throw new Error("Error parsing JSON");

        const answer = json.answer;
        const isLLM = json.is_llm;

        if (lastLoadingMessage != null) {
            lastLoadingMessage.remove()
        }
        addMessageToChat(answer, 'jose', isLLM);
        inputBar.disabled = false;
    } catch (error) {
        console.error(error);
        addMessageToChat("Désolé, j'ai eu un problème interne", 'jose', true);
        inputBar.disabled = false;
        if (lastLoadingMessage != null) {
            lastLoadingMessage.remove()
        }
    }
}

async function askLLM(question) {
    inputBar.disabled = true;
    const dataToSend = {
        question: question,
        history: messageHistory
    }
    const askMethod = {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(dataToSend)
    }

    try {
        const response = await fetch(askLLMApi, askMethod);

        if (!response.ok) {
            throw new Error("Erreur de communication")
        }
        const blob = await response.blob();
        const text = await blob.text();
        const json = JSON.parse(text);
        if (json == null) throw new Error("Error parsing JSON");

        const answer = json.answer;

        if (lastLoadingMessage != null) {
            lastLoadingMessage.remove()
        }
        addMessageToChat(answer, 'jose', true);
        inputBar.disabled = false;
    } catch (error) {
        console.error(error);
        addMessageToChat("Désolé, j'ai eu un problème interne", 'jose', true);
        inputBar.disabled = false;
        if (lastLoadingMessage != null) {
            lastLoadingMessage.remove()
        }
    }
}

//const inputBar = document.getElementById("question-bar");

inputBar.addEventListener("keypress", function (event) {
    if (event.key === "Enter") {
        event.preventDefault();
        sendQuestion();
    }
})