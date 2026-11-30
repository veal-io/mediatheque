# Mediatheque

A desktop app for downloading YouTube, TikTok, Instagram, Facebook, Reddit and X videos, screenshotting articles, and unpacking Patron CSV for our MOGRT.

## Run it

Double-click **`Mediatheque.bat`**. The first launch sets up a private Python environment, which takes about a minute. After that it opens straight away.

## Video Downloader

Videos are downloaded to the selected output folder and are named automatically: "@handle" for verticals and "Title | User" for YouTube. **Copy Source** copies the file text to clipboard, which can be pasted as on-screen credits.

## Article Screenshots

- **Import Script…** (or drag a PDF or Word script onto the window) queues every article hyperlinked in the imported DOCX file. TikTok, Instagram and YouTube links are set aside, and **Send Video Links to Downloader** queues them in the Downloader.
- **Link** adds an article and opens the capture window for screenshotting. If the capture window is already open, it joins the queue.

| Click | Screenshot what's inside the box |
| **Y** / **A** / **N** | Keep and go to the next article / keep and take another here / retake |
| Opt+Wheel / Ctrl+Wheel | Make the box taller or shorter / wider or narrower (it starts 4:1) |
| Hold Shift | Box fills the whole screen |
| **B** | Browse mode: use the page normally, to sign in, close a popup or pass an age gate. **B** again to go back to capturing |
| **Record Screen** button or **V** | Record the screen instead (see below) |
| **C** | Hide or show sticky headers and floating bars |
| **H** | Hide or show the script passage panel (captures started from a script) <!-- script-line --> |
| **R** | Reset the page: reload it, return to the quote and replay the highlight. In review, also throws away the shot |
| **S** / **Esc** | Skip this article / finish the session |

**Recording the screen:** click **● Record Screen** in the capture window's bar, or press **V**, from the Screenshots page. The article goes full screen and works like Browse mode, so you can scroll and click normally. A small control bar at the bottom of the screen holds the buttons. You can see it, but it doesn't appear in the video.
- **● Start Recording** becomes clickable after a few seconds. **Back** returns to the Screenshotter without recording.
- **■ End Recording** finishes the video. Then choose **Save, Next Article**, **Save, Record Another**, or **Discard**, which deletes it and returns to the Screenshotter on that page.
- **Where they go:** a `Screen Records` folder in the project folder, beside `Screen Captures`. From the Screenshots page, that's inside the **Save to** folder, or beside it if **Save to** is a `Screen Captures` folder. Files are named like shots, as `7_NYT_Headline Words.mp4`, with `(2)` and so on.

Shots are saved at 3× resolution as `NYT_Headline Words.png`, with `(2)`, `(3)` and so on for more shots from the same article. Short names for common outlets are in `SITE_PREFIXES` in `mediatheque/screenshots/naming.py`. Other sites use their own name.

**Sign In to Sites…** (bottom of the Screenshots page, or **Tools > Sign In to Sites…**) opens the Screenshotter's own browser as a normal window, with links to Fortune, the NYT, WSJ, Bloomberg and other paywalled sites. Sign in there, then close it (or click **Done Signing In**). Every capture after that is signed in. Sites that normally sign you out when the browser closes are kept signed in for 30 days. Use this rather than signing in inside the capture window, where sign-in pop-ups can break. Only one of the two windows can be open at a time, so a capture waits until the Sign In window is closed.

Sign-ins and age gates you clear in the capture window are remembered for next time. Articles you skip, or don't reach before finishing, can be revisited with **Resume**.

## Credit Generator

Click **Credits** in the sidebar

1. Click **Import CSV…** and pick the Patreon members CSV, or drag the CSV onto the window.
2. The names from the `Name` column are split into three lists, in file order.
3. Click **Copy List 1/2/3** and paste each list into the credits MOGRT in Premiere.
