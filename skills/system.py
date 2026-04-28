import datetime
import os
import subprocess


def get_current_time() -> str:
    now = datetime.datetime.now()
    return now.strftime("%A, %B %d, %Y, %I:%M %p")


def set_volume(level: int) -> str:
    level = max(0, min(100, int(level)))
    try:
        from ctypes import POINTER, cast
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMasterVolumeLevelScalar(level / 100.0, None)
        return f"Volume set to {level} percent."
    except ImportError:
        return "Volume control package (pycaw) is not installed."
    except Exception as e:
        return f"Could not set volume: {e}"


def lock_screen() -> str:
    try:
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=True)
        return "Screen locked."
    except Exception as e:
        return f"Could not lock screen: {e}"


def take_screenshot(path: str = "screenshot.png") -> str:
    try:
        import pyautogui
        img = pyautogui.screenshot()
        img.save(path)
        return f"Screenshot saved to {os.path.abspath(path)}."
    except Exception as e:
        return f"Could not take screenshot: {e}"


def run_shell_command(command: str) -> str:
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30
        )
        out = (result.stdout or "").strip()
        err = (result.stderr or "").strip()
        parts = []
        if out:
            parts.append(out[:1500])
        if err:
            parts.append(f"[stderr] {err[:500]}")
        parts.append(f"[exit {result.returncode}]")
        return "\n".join(parts)
    except subprocess.TimeoutExpired:
        return "Command timed out."
    except Exception as e:
        return f"Command failed: {e}"
