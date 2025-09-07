# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import random
import requests
from bs4 import BeautifulSoup

app = FastAPI()

# Permitir conexión desde frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Definimos categorías y fuentes
categories = {
    "filosofia": [
        {"name": "Filosofía & Co", "url": "https://filco.es/", "selector": "article a[href]"},
        {"name": "La Mente Filosófica", "url": "https://www.lamenteesmaravillosa.com/category/filosofia/", "selector": "h2.entry-title a[href]"},
        {"name": "Philosophia", "url": "https://philosophia.org/blog", "selector": "h2.entry-title a[href]"},
        {"name": "El Pensador", "url": "https://www.elpensador.com", "selector": "article a[href]"},
        {"name": "Revista Filosofía", "url": "https://revistafilosofia.com", "selector": "article a[href]"},
        {"name": "Ideas Filosóficas", "url": "https://ideasfilosoficas.com", "selector": "article a[href]"}
    ],
    "feminismo": [
        {"name": "Pikara Magazine", "url": "https://www.pikaramagazine.com/", "selector": "h2.entry-title a[href]"},
        {"name": "Mujeres en Red", "url": "https://www.mujeresenred.net/", "selector": "article a[href]"},
        {"name": "Revista Feminista", "url": "https://revistafeminista.com", "selector": "article a[href]"},
        {"name": "Feminismo Hoy", "url": "https://feminismohoy.com", "selector": "article a[href]"},
        {"name": "Sororidad", "url": "https://sororidad.com", "selector": "article a[href]"},
        {"name": "Mujer y Sociedad", "url": "https://mujerysociedad.com", "selector": "article a[href]"}
    ],
    "sociologia": [
        {"name": "Sociología y Sociedad", "url": "https://sociologiaysociedad.com", "selector": "article a[href]"},
        {"name": "Revista Sociológica", "url": "https://revistasociologica.com", "selector": "article a[href]"},
        {"name": "Sociedad Hoy", "url": "https://sociedadhoy.com", "selector": "article a[href]"},
        {"name": "El Observador Social", "url": "https://elobservadorsocial.com", "selector": "article a[href]"},
        {"name": "Ideas Sociológicas", "url": "https://ideassociologicas.com", "selector": "article a[href]"},
        {"name": "Perspectiva Social", "url": "https://perspectivasocial.com", "selector": "article a[href]"}
    ],
    "psicologia": [
        {"name": "Psicología y Mente", "url": "https://www.psicologiaymente.com", "selector": "h2.entry-title a[href]"},
        {"name": "La Mente es Maravillosa", "url": "https://www.lamenteesmaravillosa.com/category/psicologia/", "selector": "h2.entry-title a[href]"},
        {"name": "PsicoActiva", "url": "https://www.psicoactiva.com", "selector": "article a[href]"},
        {"name": "Psicopedia", "url": "https://www.psicopedia.org", "selector": "article a[href]"},
        {"name": "Mental Health Magazine", "url": "https://mentalhealthmagazine.com", "selector": "article a[href]"},
        {"name": "Mindful", "url": "https://www.mindful.org", "selector": "article a[href]"}
    ],
    "espiritualidad": [
        {"name": "Zen Habits", "url": "https://zenhabits.net", "selector": "article a[href]"},
        {"name": "Elephant Journal", "url": "https://www.elephantjournal.com/spirituality/", "selector": "article a[href]"},
        {"name": "Mindful", "url": "https://www.mindful.org/category/spirituality/", "selector": "article a[href]"},
        {"name": "Revista Espiritualidad", "url": "https://revistaespiritualidad.com", "selector": "article a[href]"},
        {"name": "Conciencia Plena", "url": "https://concienciaplena.com", "selector": "article a[href]"},
        {"name": "Espiritualidad Hoy", "url": "https://espiritualidadhoy.com", "selector": "article a[href]"}
    ],
    "opinion": [
        {"name": "El País Opinión", "url": "https://elpais.com/opinion/", "selector": "article a[href]"},
        {"name": "El Mundo Opinión", "url": "https://www.elmundo.es/opinion.html", "selector": "article a[href]"},
        {"name": "ABC Opinión", "url": "https://www.abc.es/opinion/", "selector": "article a[href]"},
        {"name": "La Vanguardia Opinión", "url": "https://www.lavanguardia.com/opinion", "selector": "article a[href]"},
        {"name": "Opinión RT", "url": "https://actualidad.rt.com/opinion", "selector": "article a[href]"},
        {"name": "Opinión Público", "url": "https://www.opinionpublica.com", "selector": "article a[href]"}
    ]
}

# Función para scrapear artículos de una fuente
def scrape_articles_from_source(url, selector, source_name):
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        articles = []
        for a in soup.select(selector):
            title = a.get_text(strip=True)
            link = a["href"]
            if title and link:
                if not link.startswith("http"):
                    link = url.rstrip("/") + "/" + link.lstrip("/")
                articles.append({"title": title, "url": link, "source": source_name})
        return articles
    except Exception as e:
        print(f"Error al obtener artículos de {source_name}: {e}")
        return []

# Obtener artículos por categoría
def get_articles_by_category(category: str):
    category = category.lower()
    articles = []
    for source in categories.get(category, []):
        articles.extend(scrape_articles_from_source(source["url"], source["selector"], source["name"]))
    return articles

# Obtener artículos de todas las categorías
def get_all_articles():
    articles = []
    for cat in categories:
        articles.extend(get_articles_by_category(cat))
    return articles

# Endpoints
@app.get("/random-article")
def random_article():
    articles = get_all_articles()
    return random.choice(articles) if articles else {"error": "No se encontraron artículos"}

@app.get("/ten-articles")
def ten_articles():
    articles = get_all_articles()
    return random.sample(articles, min(10, len(articles))) if articles else {"error": "No se encontraron artículos"}

@app.get("/random-article/{category}")
def random_article_by_category(category: str):
    articles = get_articles_by_category(category)
    return random.choice(articles) if articles else {"error": f"No se encontraron artículos en la categoría {category}"}

@app.get("/ten-articles/{category}")
def ten_articles_by_category(category: str):
    articles = get_articles_by_category(category)
    return random.sample(articles, min(10, len(articles))) if articles else {"error": f"No se encontraron artículos en la categoría {category}"}

