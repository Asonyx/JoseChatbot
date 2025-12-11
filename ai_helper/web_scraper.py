import requests
from bs4 import BeautifulSoup
import re


def extract_urls(texte):
    # http[s]?://  -> Cherche http:// ou https://
    # (?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+ -> Cherche les caractères valides dans une URL

    pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'

    # Trouve toutes les occurrences
    urls = re.findall(pattern, texte)
    return urls

def get_content_url(url):
    """
    Permet de récupérer le contenu d'une page web à partir d'un URL
    :param url: L'URL de la page
    :return: Le contenu d'une page web
    """
    # Définir un User-Agent pour ne pas être bloqué par le site
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        # Récupérer la page
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Vérifie si la requête a réussi

        # Analyser le HTML
        soup = BeautifulSoup(response.text, 'html.parser')

        # Nettoyage : Supprimer les balises script, style, header, footer, et nav
        # Cela permet d'éviter de récupérer du code JS ou des menus de navigation
        for balise in soup(["script", "style", "header", "footer", "nav"]):
            balise.decompose()

        # Extraire le texte
        texte_brut = soup.get_text(separator=' ')

        # Nettoyage final (supprimer les espaces multiples et les lignes vides)
        lignes = (line.strip() for line in texte_brut.splitlines())
        texte_propre = '\n'.join(chunk for chunk in lignes if chunk)

        return texte_propre

    except requests.exceptions.RequestException as e:
        return f"Erreur lors de la requête : {e}"
