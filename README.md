# Téléchargeur de compte Twitter / X

`twitter_download.py` archive tout le contenu d'un compte : tweets (y compris
ceux qui n'ont que du texte), images, vidéos, GIFs, articles, avatar, bannière
et infos du profil. En option : les réponses, les retweets et les likes.

## Installation

```powershell
python -m pip install -r requirements.txt
```

## Connexion (obligatoire)

X n'affiche plus les tweets aux visiteurs déconnectés. Le script a besoin des
cookies d'une session connectée. Deux méthodes :

1. **Firefox** (le plus simple) : connectez-vous à x.com dans Firefox, puis
   utilisez `--cookies-from-browser firefox`.
2. **Fichier cookies.txt** : installez une extension qui exporte les cookies
   au format Netscape (par ex. « Get cookies.txt LOCALLY »), exportez les
   cookies de x.com, puis utilisez `--cookies cookies.txt`.

Lire les cookies directement depuis Chrome ou Edge échoue souvent sous Windows,
parce que ces navigateurs les chiffrent. Dans ce cas, utilisez la méthode 2.

Ce fichier de cookies donne accès à votre compte X : ne le partagez avec personne.

## Utilisation

```powershell
python twitter_download.py nasa --cookies-from-browser firefox
```

```powershell
python twitter_download.py nasa --cookies cookies.txt --replies --retweets
```

| Option | Effet |
|---|---|
| `-o DOSSIER` | dossier de sortie (défaut `./downloads`) |
| `--replies` | inclure les réponses du compte |
| `--retweets` | inclure les retweets |
| `--likes` | inclure les likes (uniquement ceux de **votre** compte : X les rend privés) |
| `--delay N` | pause entre requêtes (défaut 1 s ; à augmenter en cas de blocage) |
| `--simulate` | lister sans télécharger |
| `--export-only` | régénérer seulement `tweets.json` et `tweets.csv` |

## Résultat

```
downloads/nasa/
├── media/            images, vidéos, avatar, bannière
├── tweets/           un JSON par tweet (texte, date, stats, médias…)
├── tweets.json       tous les tweets, triés par date
├── tweets.csv        idem, ouvrable dans Excel
└── archive.sqlite3   liste de ce qui a déjà été téléchargé
```

Relancer la même commande reprend là où le script s'est arrêté et ne récupère
que les nouveaux tweets. Si X limite le nombre de requêtes, le script attend
la fin de la limite au lieu de s'arrêter.

## Limites

- X ne remonte qu'environ 3 200 tweets par timeline. Pour un compte plus ancien
  ou plus actif, la recherche avancée permet d'aller plus loin. Il faut la
  lancer directement avec gallery-dl :
  `python -m gallery_dl --cookies cookies.txt "https://x.com/search?q=from:nasa until:2015-01-01"`.
- Pour archiver **votre propre** compte en entier, l'export officiel
  (Paramètres → Votre compte → Télécharger une archive de vos données) reste
  le plus complet.
- Respectez les conditions d'utilisation de X et les droits des auteurs sur
  les contenus téléchargés.
