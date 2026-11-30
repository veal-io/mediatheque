#!/bin/bash
# Launches Mediatheque on a Mac (double-click in Finder). On first run, sets up its private
# Python environment. Then it starts Mediatheque on its own and closes this Terminal window.
cd "$(dirname "$0")" || exit 1

# A downloaded copy is quarantined by macOS. Once you've chosen to open this file, clear that for the
# whole Mediatheque folder, so Mediatheque.app (and later updates) open without the warning.
xattr -dr com.apple.quarantine . 2>/dev/null

# Python 3.10 or newer. python.org's comes first: an app opened from Finder only sees the Mac's own
# python3, Apple's 3.9 from its developer tools, which is too old.
ok_python() { [ -x "$1" ] && "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; }
pick_python() {
    for v in 20 19 18 17 16 15 14 13 12 11 10; do
        ok_python "/Library/Frameworks/Python.framework/Versions/3.$v/bin/python3" \
            && { echo "/Library/Frameworks/Python.framework/Versions/3.$v/bin/python3"; return 0; }
    done
    for py in /opt/homebrew/bin/python3 /usr/local/bin/python3 "$(command -v python3)"; do
        ok_python "$py" && { echo "$py"; return 0; }
    done
    return 1
}

# Set up with a Python that was too old (or has since been removed): start again.
if [ -e ".venv" ] && ! ok_python ".venv/bin/python"; then
    echo "The Python environment is too old or broken: setting it up again."
    rm -rf .venv
fi

if [ ! -x ".venv/bin/python" ]; then
    echo "Setting up Mediatheque for the first time. This takes a few minutes..."
    if ! PY="$(pick_python)"; then
        echo "Python 3.10 or newer is needed: https://www.python.org/downloads/macos/"
        read -n 1 -s -r -p "Press any key to close."
        exit 1
    fi
    "$PY" -m venv .venv || { read -n 1 -s -r -p "Couldn't set up Python. Press any key to close."; exit 1; }
    .venv/bin/python -m pip install --upgrade pip
    .venv/bin/python -m pip install -r requirements.txt || { read -n 1 -s -r -p "Press any key to close."; exit 1; }
    .venv/bin/python -m mediatheque.reqcheck --mark
fi

# Packages added since the last launch (by an update, say) are installed now; otherwise this is quick.
.venv/bin/python -m mediatheque.reqcheck || { .venv/bin/python -m pip install -r requirements.txt && .venv/bin/python -m mediatheque.reqcheck --mark; }

# Mediatheque's own browser (Chrome for Testing), a separate app from Google Chrome, so the
# browser it runs in the background never stops your Chrome from opening. Downloaded once.
if ! .venv/bin/python -c "import sys; from mediatheque.screenshots.naming import own_browser; sys.exit(0 if own_browser() else 1)" 2>/dev/null; then
    echo "Downloading Mediatheque's own browser (once, a few minutes)..."
    .venv/bin/python -m playwright install chromium || echo "Couldn't download it; Mediatheque will use Google Chrome for now."
fi

# Mediatheque.app: the same thing as a normal app, with no Terminal window. Made (or refreshed
# after a Python update) here; after that, open Mediatheque with it.
.venv/bin/python -m mediatheque.macapp --check 2>/dev/null || .venv/bin/python -m mediatheque.macapp

# Start Mediatheque on its own, then close this Terminal window: it isn't needed while Mediatheque runs.
if [ -x "Mediatheque.app/Contents/MacOS/Mediatheque-python" ]; then
    echo "Starting Mediatheque..."
    open "Mediatheque.app"   # under its own name and icon
else
    echo "Starting Mediatheque (it shows as Python in the Dock)..."
    nohup .venv/bin/python -m mediatheque >/dev/null 2>&1 &
fi
# Closed a moment after this script has finished, so Terminal doesn't ask about a running process.
TTY="$(tty)"
nohup bash -c "sleep 1; osascript -e 'tell application \"Terminal\" to close (every window whose tty of tab 1 is \"$TTY\")'" </dev/null >/dev/null 2>&1 &
disown
exit 0
