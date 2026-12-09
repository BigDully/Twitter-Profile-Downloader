#!/usr/bin/env python3
"""
Télécharge tout le contenu d'un compte Twitter / X :
  - tweets (y compris les tweets texte seul)
  - images, vidéos, GIFs
  - avatar et bannière du profil
  - (option) réponses, retweets, likes
Puis génère un export global tweets.json + tweets.csv.

S'appuie sur gallery-dl (https://github.com/mikf/gallery-dl), qui suit les
évolutions de l'API de X. Depuis 2023, X exige d'être connecté pour lire un
profil : il faut donc fournir les cookies d'une session connectée.

Exemples :
    python twitter_download.py nasa --cookies-from-browser firefox
    python twitter_download.py nasa --cookies cookies.txt --replies --retweets
    python twitter_download.py nasa --cookies cookies.txt --likes -o D:\\Archives
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def check_gallery_dl() -> None:
    if importlib.util.find_spec("gallery_dl") is None:
        sys.exit(
            "gallery-dl n'est pas installé. Installez-le avec :\n"
            "    python -m pip install -U gallery-dl\n"
        )


def build_config(args: argparse.Namespace, account_dir: Path) -> dict:
    include = ["info", "avatar", "background",
               "with-replies" if args.replies else "tweets", "articles"]

    return {
        "extractor": {
            "base-directory": str(account_dir),
            # Fichier d'archive : permet de reprendre / mettre à jour sans
            # retélécharger ce qui l'a déjà été.
            "archive": str(account_dir / "archive.sqlite3"),
            "sleep-request": [args.delay, args.delay * 2],
            "twitter": {
                "include": include,
                "text-tweets": True,     # inclure les tweets sans média
                "replies": args.replies,
                "retweets": args.retweets,
                "quoted": False,
                "videos": True,
                "unique": True,
                "ratelimit": "wait",     # attendre la fin du rate-limit au lieu d'échouer
                # médias rangés par sous-dossier : timeline, likes, ...
                "directory": ["media"],
                "filename": "{date:%Y-%m-%d}_{tweet_id}_{num}.{extension}",
                "postprocessors": [
                    {
                        # Un fichier JSON par tweet avec tout son contenu
                        # (texte, date, stats, auteur, médias...).
                        "name": "metadata",
                        "event": "post",
                        "directory": "../tweets",
                        "filename": "{tweet_id}.json",
                        "mode": "json",
                    }
                ],
            },
        },
        "downloader": {"retries": 5},
        "output": {"mode": "auto"},
    }


def run_gallery_dl(args: argparse.Namespace, config: dict) -> int:
    with tempfile.NamedTemporaryFile(
        "w", suffix=".json", delete=False, encoding="utf-8"
    ) as fp:
        json.dump(config, fp, indent=2)
        config_path = fp.name

    cmd = [sys.executable, "-m", "gallery_dl", "--config-ignore", "-c", config_path]
    if args.cookies:
        cmd += ["--cookies", str(args.cookies)]
    elif args.cookies_from_browser:
        cmd += ["--cookies-from-browser", args.cookies_from_browser]
    if args.simulate:
        cmd.append("--simulate")
    if args.verbose:
        cmd.append("--verbose")
    cmd.append(f"https://x.com/{args.username}")
    if args.likes:
        # Les likes sont privés sur X depuis 2024 : seuls ceux de votre propre
        # compte (celui des cookies) sont accessibles.
        cmd.append(f"https://x.com/{args.username}/likes")

    try:
        return subprocess.call(cmd)
    except KeyboardInterrupt:
        print("\nInterrompu. Relancez la même commande pour reprendre.")
        return 130
    finally:
        Path(config_path).unlink(missing_ok=True)


def export_tweets(account_dir: Path) -> int:
    """Regroupe les JSON individuels en tweets.json et tweets.csv."""
    tweets_dir = account_dir / "tweets"
    if not tweets_dir.is_dir():
        return 0

    tweets = []
    for f in tweets_dir.glob("*.json"):
        try:
            t = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"Ignoré {f.name} : {e}", file=sys.stderr)
            continue
        # avatar, bannière et fiche profil ne sont pas des tweets
        if t.get("subcategory") in ("avatar", "background", "info") or not t.get("tweet_id"):
            continue
        tweets.append(t)

    tweets.sort(key=lambda t: str(t.get("date", "")))

    (account_dir / "tweets.json").write_text(
        json.dumps(tweets, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )

    fields = [
        "tweet_id", "date", "author", "content", "lang",
        "favorite_count", "retweet_count", "reply_count", "quote_count",
        "is_reply", "is_retweet", "media_count", "url",
    ]
    with open(account_dir / "tweets.csv", "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=fields)
        w.writeheader()
        for t in tweets:
            author = (t.get("author") or {}).get("name", "")
            tid = t.get("tweet_id", "")
            w.writerow({
                "tweet_id": tid,
                "date": t.get("date", ""),
                "author": author,
                "content": t.get("content", ""),
                "lang": t.get("lang", ""),
                "favorite_count": t.get("favorite_count", ""),
                "retweet_count": t.get("retweet_count", ""),
                "reply_count": t.get("reply_count", ""),
                "quote_count": t.get("quote_count", ""),
                "is_reply": bool(t.get("reply_id")),
                "is_retweet": bool(t.get("retweet_id")),
                "media_count": t.get("count", 0),
                "url": f"https://x.com/{author}/status/{tid}" if author and tid else "",
            })
    return len(tweets)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Télécharge tout le contenu d'un compte Twitter / X.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("Exemples :", 1)[1] if "Exemples :" in __doc__ else None,
    )
    p.add_argument("username", help="nom du compte, avec ou sans @ (ex: nasa)")
    p.add_argument("-o", "--output", type=Path, default=Path("downloads"),
                   help="dossier de sortie (défaut : ./downloads)")

    auth = p.add_mutually_exclusive_group()
    auth.add_argument("--cookies", type=Path,
                      help="fichier cookies.txt (format Netscape) d'une session X connectée")
    auth.add_argument("--cookies-from-browser", metavar="NAVIGATEUR",
                      help="lire les cookies depuis un navigateur : firefox, edge, chrome...")

    p.add_argument("--replies", action="store_true", help="inclure les réponses")
    p.add_argument("--retweets", action="store_true", help="inclure les retweets")
    p.add_argument("--likes", action="store_true", help="inclure les tweets likés (uniquement pour votre propre compte)")
    p.add_argument("--delay", type=float, default=1.0,
                   help="pause entre requêtes en secondes (défaut : 1)")
    p.add_argument("--simulate", action="store_true",
                   help="lister sans rien télécharger")
    p.add_argument("--export-only", action="store_true",
                   help="ne rien télécharger, seulement régénérer tweets.json / tweets.csv")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args()
    args.username = args.username.lstrip("@").strip()
    return args


def main() -> int:
    args = parse_args()
    account_dir = (args.output / args.username).resolve()
    account_dir.mkdir(parents=True, exist_ok=True)

    code = 0
    if not args.export_only:
        check_gallery_dl()
        if not (args.cookies or args.cookies_from_browser):
            print("Attention : aucun cookie fourni. X bloque généralement les "
                  "visiteurs non connectés (voir --cookies / --cookies-from-browser).\n")
        print(f"Téléchargement de @{args.username} vers {account_dir}\n")
        code = run_gallery_dl(args, build_config(args, account_dir))

    if not args.simulate:
        n = export_tweets(account_dir)
        print(f"\n{n} tweet(s) exporté(s) dans {account_dir / 'tweets.csv'}")
        if n == 0 and code != 0:
            print("\nAucun tweet récupéré : X exige une session connectée.\n"
                  "- Avec --cookies-from-browser chrome : fermez complètement Chrome "
                  "puis relancez (Chrome verrouille ses cookies quand il est ouvert).\n"
                  "- Sinon, exportez cookies.txt depuis Chrome et utilisez --cookies cookies.txt "
                  "(voir README.md).")
    return code


if __name__ == "__main__":
    sys.exit(main())
