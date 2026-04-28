import subprocess

APP_ALIASES = {
    "chrome": "chrome",
    "google chrome": "chrome",
    "firefox": "firefox",
    "edge": "msedge",
    "microsoft edge": "msedge",
    "notepad": "notepad",
    "calculator": "calc",
    "calc": "calc",
    "explorer": "explorer",
    "file explorer": "explorer",
    "spotify": "spotify",
    "discord": "discord",
    "vscode": "code",
    "visual studio code": "code",
    "code": "code",
    "cmd": "cmd",
    "command prompt": "cmd",
    "powershell": "powershell",
    "terminal": "wt",
    "paint": "mspaint",
    "control panel": "control",
    "settings": "ms-settings:",
}


def open_application(name: str) -> str:
    key = name.lower().strip()
    target = APP_ALIASES.get(key, name)
    try:
        if target.startswith("ms-settings:"):
            subprocess.Popen(["start", target], shell=True)
        else:
            subprocess.Popen(f'start "" "{target}"', shell=True)
        return f"Opened {name}."
    except Exception as e:
        return f"Could not open {name}: {e}"
