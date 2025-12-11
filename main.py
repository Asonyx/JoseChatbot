from flask import Flask, render_template, request, jsonify
import question_detect.question_detect as qd

# Permet de choisir l'API utilisé pour le LLM
# Valeurs acceptés : 'Mistral', 'Google'
API_TYPE = "Mistral"

ACCEPTED_VALUES = ["Mistral", "Google"]
if API_TYPE not in ACCEPTED_VALUES:
    print(f"Attention, le LLM sélectionné '{API_TYPE}' est incorrect !")
    print(f"Veuiller sélectionner un API parmis la liste suivante : {ACCEPTED_VALUES}")
    exit(1)

print("Starting server...")
app = Flask(__name__)

@app.route('/')
def home():
    return render_template("index.html")

@app.route("/api/ask", methods=["POST"])
def question():
    """
    Route de l'API permettant au client web de communiquer la question posé au chatbot
    """
    history = request.json["history"][-12:-1] # On tronque l'historique afin de ne pas surcharger les requêtes
    user_question = request.json["question"]
    (answer, score) = qd.ask_question(user_question)
    is_llm = False
    print(user_question)
    print("Score : " + str(score))

    if score < 0.5:
        answer = qd.ask_llm(user_question, history)
        if type(answer) != str:
            answer = answer.text
        is_llm = True

    return jsonify({"question": user_question, "answer": answer, "score": score, "is_llm": is_llm})

@app.route("/api/ask-llm", methods=["POST"])
def question_llm():
    """
    Route de l'API permettant au chatbot d'envoyer une question directement au LLM
    """
    history = request.json["history"][-12:-2] # On tronque l'historique afin de ne pas surcharger les requêtes
    user_question = request.json["question"]
    answer = qd.ask_llm(user_question, history).text
    return jsonify({"answer": answer})

app.run()