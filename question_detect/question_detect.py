print("Loading libraries...")

from sentence_transformers import SentenceTransformer
from sentence_transformers import util
import spicy as sp
import json
from google import genai
from google.genai.errors import ClientError
import ai_helper.helper as helper
from ai_helper.keys import GOOGLE_API
from main import API_TYPE

print("Loading model...")
MODEL =  SentenceTransformer("dangvantuan/sentence-camembert-base")

print("Connecting to google's api...")

GEMINI_CLIENT = genai.Client(api_key=GOOGLE_API)
GEMINI_MODEL = "gemini-2.0-flash-lite"

print("Loading q&a...")
with open("./question_detect/qa.json","r", encoding="utf-8") as f:
    QA = helper.clean_dict(json.load(f))

QUESTIONS = list(QA.keys())

print("Loading embeddings...")
# Créer les embeddings des questions de la base de données
EMBEDDINGS = MODEL.encode(QUESTIONS)

print("Chatbot components fully loaded")

def distance(user_emb, ref_emb):
    """
    Deprecated method use distance_best_match instead
    :param user_emb: L'embedding de la question
    :param ref_emb: Les embeddings des questions de référence
    :return: Une liste des distances cosinus entre l'embedding de la question et de chaque référence
    """
    emb_dist = {}
    for embedding in ref_emb:
        dist = 1 - sp.spatial.distance.cosine(user_emb, embedding)
        emb_dist[dist] = EMBEDDINGS
    return emb_dist

def distance_best_match(user_emb, ref_emb):
    """
    Permet de récupérer la question la plus pertinente, ainsi que son score de pertinence
    :param user_emb: L'embedding de la question
    :param ref_emb: Les embeddings des questions de référence
    :return: La question de référence la plus pertinente, ainsi que son score de pertinence
    """
    scores = util.cos_sim(user_emb, ref_emb)[0]
    best_match_index = scores.argmax()
    best_match = scores[best_match_index]
    return best_match_index, best_match


def get_best_match(distances):
    """
    Deprecated method use distance_best_match instead
    :param distances: La liste des distances cosinus
    :return: L'indice et le score de la meilleur distance
    """
    max_dist = -float("inf")
    best_match = -1
    for i, dist in enumerate(distances):
        if dist > max_dist:
            max_dist = dist
            best_match = i
    return best_match, max_dist


def ask_question(question: str):
    """
    :param question: The question to ask
    :return: The best answer and the score (between -1 (usually 0) and 1)
    """
    question = helper.clean_question_for_transformer(question)
    q_embedding = MODEL.encode(question)
    best_match, dist = distance_best_match(q_embedding, EMBEDDINGS)

    return str(QA[QUESTIONS[best_match]]), float(dist)


def ask_llm(question, history):
    """
    Permet d'envoyer une question au LLM
    :param question: La question
    :param history: L'historique du chat (pour le contexte)
    :return: La réponse du LLM
    """
    if API_TYPE == "Mistral":
        return ask_mistral_llm(question, history)

    try :
        prompt = helper.convert_history_and_question(question, history)
        return GEMINI_CLIENT.models.generate_content(model=GEMINI_MODEL, contents=prompt)
    except ClientError as e:
        if "429" in str(e):
            return "Doucement !\nTrop de requêtes m'ont été envoyer, j'ai besoin d'un petit temps de repos."
        else:
            return "J'ai quelques difficultés techniques en ce moment, réessaye plus tard."

def ask_mistral_llm(question, history):
    """
    Permet d'envoyer une question au LLM de Mistral
    :param question: La question
    :param history:  L'historique du chat (pour le contexte)
    :return: La réponse du LLM
    """
    reponse = helper.ask_mistral(question, history, "mistral-small-latest")
    answer = helper.try_extract_answer(reponse)
    if answer is None:
        return "Oops, il semble que j'ai certaines difficultés à répondre"
    return answer


"""
while True:
    user_input = input("> ")
    user_embeddings = model.encode(user_input)
    distances = distance(user_embeddings, embeddings)
    best = get_best_match(distances)

    print(questions[best])
    print(qa[questions[best]])
    for i, dist in enumerate(distances):
        print(f"{dist}, {questions[i]}")
"""