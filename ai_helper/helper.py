import unicodedata
import re
import ai_helper.web_scraper as scraper
from ai_helper.keys import MISTRAL_KEY

INITIAL_PROMPT = """Tu es José, l'assistant pour les étudiants de l'USMB (l'université savoie mont blanc), et en particulier de l'école Polytech Annecy-Chambery, tu as été sélectionné parmis les meilleurs agents pour ce travail.
Le principe de ta mission est simple : Répondre de la manière la plus précise aux étudiants, que des faits réel, pas de place au doute, ne réponds pas ou réponds 'Je ne sais pas' en cas de doute, afin de bien informer les étudiants
Tu vas recevoir des questions qui risque d'être précises, et la plupart du temps assez courte.
Le format de réponse attendu est la réponse la plus courte et efficace possible, à moins que cela ne réduise considérablement la qualité de la réponse, ou que l'utilisateur t'as indiquer qu'il souhaite une réponse détailler.
N'utilises pas de LaTex dans tes réponses, il n'est pas supporté.
Si un utilisateur te demande une question dans une certaine langue, répond-lui dans la langue de la question."""

def convert_history_and_question(question: str, history: list[dict[str,str]]):
    """
    Permet de formatter un prompt pour le LLM
    :param question: La question à poser au LLM
    :param history: L'historique du chat (pour le contexte)
    :return: Le prompt prêt à être envoyé au LLM
    """
    final_prompt = "<init>" + INITIAL_PROMPT + "</init>" + "\n<historique_des_messages>"
    for messages in history:
        msg = messages["message"]
        sender = messages["sender"]
        final_prompt += f"<message author='{sender}'>{msg}</message>\n"
    final_prompt += "</historique_des_messages>"
    final_prompt += f"<question>{question}</question>"
    urls = scraper.extract_urls(question)
    if len(urls) > 0:
        for url in urls:
            final_prompt += f"<source url='{url}'>{scraper.get_content_url(url)}</source>"
    final_prompt += "Réponse :"
    return final_prompt


def clean_dict(d: dict[str, str]) -> dict:
    """
    Clean question (in keys)
    """
    new_dict = {}
    for k, v in d.items():
        new_dict[clean_question_for_transformer(k)] = v
    return new_dict




def clean_question_for_transformer(text):
    text = unicodedata.normalize('NFKC', text)

    text = text.replace('’', "'").replace('‘', "'")
    text = text.replace('“', '"').replace('”', '"')

    text = text.strip()
    text = re.sub(r'\s+', ' ', text)

    return text

import requests, json



def ask_mistral(question, history, model):
    url = "https://api.mistral.ai/v1/chat/completions"
    headers = {"Content-Type": "application/json", "Accept": "application/json",
               "Authorization": f"Bearer {MISTRAL_KEY}"}
    messages = [{"role": "system", "content": INITIAL_PROMPT}]
    for msg in history:
        messages.append({"role": msg["sender"].replace("jose", "assistant"), "content": msg["message"]})
    messages.append({"role": "user", "content": question})
    data = {"model": model, "messages": messages}
    response = requests.post(url, headers=headers, data=json.dumps(data))
    return response.json()

def try_extract_answer(response):
    try:
        finish_reason = response["choices"][0]["finish_reason"]
        message_content = response["choices"][0]["message"]["content"]
        answer = ""
        if finish_reason != "stop":
            answer += "(Message potentiellement imcomplet) "
        answer += message_content
        return answer
    except KeyError or IndexError or TypeError as err:
        print(json.dumps(response, indent=4))
        print(err)
        return None
