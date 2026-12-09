# Twitter / X Account Downloader

`twitter_download.py` archives all content from an account: tweets (including
text-only posts), images, videos, GIFs, articles, avatar, banner,
and profile information. Optional: replies, retweets, and likes.

## Facility

```powershell
python -m pip install -r requirements.txt
```

<<<<<<< HEAD
## Login (Required)

X no longer displays tweets to logged-out visitors. The script requires
cookies from an active, logged-in session. Two methods are available:

1. **Firefox** (easiest): Log in to x.com in Firefox, then
use `--cookies-from-browser firefox`.
2. **cookies.txt file**: Install an extension that exports cookies
in Netscape format (e.g., "Get cookies.txt LOCALLY"), export the
cookies for x.com, then use `--cookies cookies.txt`.

Reading cookies directly from Chrome or Edge often fails on Windows
because these browsers encrypt them. In such cases, use method 2.

This cookie file provides access to your X account; do not share it with anyone.

## Usage

```powershell
python twitter_download.py accountname --cookies-from-browser firefox
```

```powershell
python twitter_download.py accountname --cookies cookies.txt --replies --retweets
```

| Options | Effect |
|---|---|
| `-o FOLDER` | Output directory (default: `./downloads`) |
| `--replies` | Include the account's replies |
| `--retweets` | Include retweets |
| `--likes` | Include likes (only from **your** account;
| `--delay N` | pause between requests (default: 1s; increase if you encounter blocks) |
| `--simulate` | list items without downloading |
| `--export-only` | regenerate only `tweets.json` and `tweets.csv` |

## Output
##Output

```
├── media/            images, videos, avatar, banner
├── tweets/           one JSON file per tweet (text, date, stats, media, etc.)
downloads/accountname/
- tweets.json all tweets, sorted by date
- tweets.csv same as above, can be opened in Excel
```

Running the same command again will resume from where the script left off,
fetching only new tweets. If X (formerly Twitter) imposes a request limit,
the script will wait for the limit to expire rather than stopping.

## Limitations

- X only provides access to approximately 3,200 tweets per timeline. For older
or more active accounts, you can use advanced search to go further back. 
Run this directly via `gallery-dl`:
`python -m gallery_dl --cookies cookies.txt "https://x.com/search?q=from:nasa until:2015-01-01"`.
`python -m gallery_dl --cookies cookies.txt "https://x.com/search?q=from:accountname until:2015-01-01"`.
- To archive your **own** account in its entirety, the official export
feature (Settings → Your account → Download an archive of your data)
remains the most comprehensive option.
- Please respect X’s Terms of Service and the copyright/rights of the
original creators regarding any downloaded content.
=======
## Login (required)

X no longer displays tweets to logged out visitors. The script needs
cookies from a connected session. Two methods:

1. **Firefox** (the simplest): log in to x.com in Firefox, then
use `--cookies-from-browser firefox`.
2. **cookies.txt file**: install an extension that exports cookies
in the Netscape format (e.g., "Get cookies.txt LOCALLY"), export the
cookies for x.com, then use `--cookies cookies.txt`.

Reading cookies directly from Chrome or Edge often fails on Windows,
because these browsers encrypt them. In such cases, use method 2.

This cookie file provides access to your X account: do not share it with anyone.

## Usage

```powershell
python twitter_download.py accountname --cookies-from-browser firefox
```

```powershell
python twitter_download.py accountname --cookies cookies.txt --replies --retweets
```

| Option | Effect |
|---|---|
| `-o FOLDER` | output folder (default: `./downloads`) |
| `--replies` | include replies from the account |
| `--retweets` | include retweets |
| `--likes` | include likes (only those from **your** account: X makes them private) |
| `--delay N` | pause between requests (default: 1s; increase if you get blocked) |
| `--simulate` | list items without downloading |
| `--export-only` | regenerate only `tweets.json` and `tweets.csv` | ## Result

```
downloads/accountname/
- media/            images, videos, avatar, banner
- tweets/           one JSON file per tweet (text, date, stats, media, etc.)
- tweets.json       all tweets, sorted by date
- tweets.csv        same as above, can be opened in Excel
- archive.sqlite3   list of items already downloaded
```

Running the same command again will resume from where the script left off,
fetching only new tweets. If X limits the