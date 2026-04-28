import urllib.parse
import webbrowser


def open_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        webbrowser.open(url)
        return f"Opened {url} in browser."
    except Exception as e:
        return f"Could not open URL: {e}"


def web_search_browser(query: str) -> str:
    encoded = urllib.parse.quote(query)
    return open_url(f"https://www.google.com/search?q={encoded}")
