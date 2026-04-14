import pandas as pd
import requests
from scipy.stats import poisson

# 🔐 CONFIG
TOKEN = "8610704114:AAHDVl0AKqovnHUjq4HUoFq-EDeisB8hrf0"
CHAT_ID = "6559526235"

# 📊 DATA
urls = [
    "https://www.football-data.co.uk/mmz4281/2324/E0.csv",
    "https://www.football-data.co.uk/mmz4281/2324/SP1.csv",
    "https://www.football-data.co.uk/mmz4281/2324/D1.csv",
    "https://www.football-data.co.uk/mmz4281/2324/I1.csv"
]

dfs = [pd.read_csv(url) for url in urls]
data = pd.concat(dfs)

home_scored = data.groupby("HomeTeam")["FTHG"].mean()
home_conceded = data.groupby("HomeTeam")["FTAG"].mean()

away_scored = data.groupby("AwayTeam")["FTAG"].mean()
away_conceded = data.groupby("AwayTeam")["FTHG"].mean()

# 📅 PARTIDOS (mañana)
url = "https://www.thesportsdb.com/api/v1/json/3/eventsnextleague.php?id=4328"
response = requests.get(url)
events = response.json().get("events", [])

mensaje = "📅 PARTIDOS DE MAÑANA\n\n"

for e in events:
    local = e["strHomeTeam"]
    visitante = e["strAwayTeam"]

    try:
        goles_local = (home_scored[local] + away_conceded[visitante]) / 2
        goles_visitante = (away_scored[visitante] + home_conceded[local]) / 2

        prob_over = 0
        for i in range(5):
            for j in range(5):
                prob = poisson.pmf(i, goles_local) * poisson.pmf(j, goles_visitante)
                if i + j > 2:
                    prob_over += prob

        prob_btts = 1 - (
            poisson.pmf(0, goles_local) +
            poisson.pmf(0, goles_visitante) -
            poisson.pmf(0, goles_local) * poisson.pmf(0, goles_visitante)
        )

        if prob_over > 0.55 or prob_btts > 0.55:
            mensaje += f"{local} vs {visitante}\nOver: {prob_over*100:.1f}% | BTTS: {prob_btts*100:.1f}%\n\n"

    except:
        continue

if mensaje.strip() == "📅 PARTIDOS DE MAÑANA":
    mensaje += "❌ No hay apuestas claras"

# 📲 TELEGRAM
requests.get(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
             params={"chat_id": CHAT_ID, "text": mensaje})
