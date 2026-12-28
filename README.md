<div align="center">

# WhatsApp Screenshot Cropper Bot

**Precision OpenCV Slicing & Async Telegram Automation for Mobile Chat-List Screenshots**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.10%20Headless-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Telegram Bot API](https://img.shields.io/badge/Telegram%20Bot%20API-v21%20Async-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.26-013243?style=for-the-badge&logo=numpy&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

*Send a full iPhone WhatsApp chat-list screenshot and receive up to 8 cleanly isolated conversation slices in seconds — built with bottom-anchored geometric calibration and zero persistent user data.*

</div>

---

## Why This Exists

Manually cropping individual conversations out of chat-list screenshots for archiving, reporting, or content curation is slow and inconsistent. Even naive fixed-height grid slicing drifts vertically on mobile UIs because of dynamic status bars, search headers, and subtle sub-pixel row spacing.

**WhatsApp Screenshot Cropper Bot** solves this with a **bottom-anchored reverse-indexing geometry engine** paired with progressive per-row micro-padding, wrapped inside a stateless, concurrency-safe Telegram bot.

---

## System Pipeline

```mermaid
flowchart LR
    A["User Sends Screenshot<br/>(Telegram Photo)"] --> B["Create Isolated Workspace<br/>workspace_{chat_id}_{msg_id}"]
    B --> C["Download Highest-Res Image<br/>Async Telegram File API"]
    C --> D["OpenCV Calibration Engine<br/>Bottom-Anchored 8-Row Slicer"]
    D --> E["Sequential Photo Delivery<br/>chat_01.jpg → chat_08.jpg"]
    E --> F["Guaranteed Cleanup<br/>finally: shutil.rmtree()"]
```

---

## Key Engineering Highlights

* **Bottom-Anchored Micro-Calibration (`OpenCV`):** Anchors slicing to the bottom margin (`86.2%` of image height) and steps upward across 8 rows (`9.3%` base height each) with progressive top/bottom padding ratios to eliminate cumulative vertical drift.
* **Async-First Bot Architecture (`python-telegram-bot v21`):** Uses non-blocking `async/await` handlers with live status message updates (`Received → Extracted → Cleanup`) for a responsive user experience.
* **Concurrency-Safe Workspaces:** Generates a unique temporary directory per request (`workspace_{chat_id}_{message_id}`), preventing file collisions when multiple users or screenshots are processed simultaneously.
* **Privacy-First & Zero Disk Bloat:** Wraps every execution in a `try...except...finally` lifecycle so raw screenshots and cropped slices are permanently wiped immediately after delivery — even if an error occurs mid-flight.
* **Server-Ready Image Processing:** Built on `opencv-python-headless` with zero GUI/X11 dependencies, ready for lightweight Linux containers, VPS deployments, or serverless runners.

---

## Calibration Engine Breakdown

Instead of hardcoded pixel coordinates that break across screen resolutions, every slice boundary is computed proportionally from the input image height $H$:

$$\text{row\_bottom}_i = \lfloor 0.862 \cdot H \rfloor - (7 - i) \cdot \lfloor 0.093 \cdot H \rfloor$$

$$y_{\text{start}} = \max\left(0,\ (\text{row\_bottom}_i - \text{row\_height}) + \lfloor p_{\text{top}, i} \cdot H \rfloor\right)$$

$$y_{\text{end}} = \min\left(H,\ \text{row\_bottom}_i + \lfloor p_{\text{bottom}, i} \cdot H \rfloor\right)$$

| Row Index | Output File | Top Padding Ratio ($p_{\text{top}}$) | Bottom Padding Ratio ($p_{\text{bottom}}$) | Position |
| :---: | :--- | :---: | :---: | :--- |
| `0` | `chat_01.jpg` | `0.046` | `0.058` | Top conversation |
| `1` | `chat_02.jpg` | `0.043` | `0.056` | Row 2 |
| `2` | `chat_03.jpg` | `0.041` | `0.054` | Row 3 |
| `3` | `chat_04.jpg` | `0.039` | `0.052` | Row 4 |
| `4` | `chat_05.jpg` | `0.037` | `0.050` | Row 5 |
| `5` | `chat_06.jpg` | `0.035` | `0.048` | Row 6 |
| `6` | `chat_07.jpg` | `0.033` | `0.046` | Row 7 |
| `7` | `chat_08.jpg` | `0.032` | `0.044` | Bottom conversation |

---

## Repository Structure

```text
whatsapp-screenshot-cropper-bot/
├── main.py             # Async Telegram handlers + OpenCV bottom-anchored cropping engine
├── requirements.txt    # Pinned production dependencies (PTB v21, headless OpenCV, NumPy)
├── .env.example        # Environment variable template
├── .gitignore          # Excludes .env, caches, and temporary workspace_* directories
├── LICENSE             # MIT License
└── README.md
```

---

## Quick Start

### 1. Clone & Install Dependencies
```bash
git clone [https://github.com/Abdallah12Ahmed/whatsapp-screenshot-cropper-bot.git](https://github.com/Abdallah12Ahmed/whatsapp-screenshot-cropper-bot.git)
cd whatsapp-screenshot-cropper-bot
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Your Bot Token
Create a bot via [@BotFather](https://t.me/BotFather) on Telegram, then configure your local environment:
```bash
cp .env.example .env
```
Edit `.env`:
```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
```

### 3. Run the Bot
```bash
python main.py
```

---

## Usage

1. Open your bot in Telegram and send `/start`.
2. Send any iPhone WhatsApp chat-list screenshot as a **Photo**.
3. The bot downloads the highest-resolution variant (`photo[-1]`), slices all 8 chat rows, replies with each cropped image in order, and wipes the temporary workspace.

---

## Adapting to Other Screen Aspect Ratios

To calibrate the slicer for Android layouts or different iOS display scales, adjust the proportional constants at the top of `main.py`:

* `BOTTOM_MARGIN_RATIO` — Vertical anchor of the bottom-most chat row (`0.862` default).
* `ROW_HEIGHT_RATIO` — Nominal height of each chat row relative to screen height (`0.093` default).
* `ROW_PADDINGS` — Per-row `(bottom_padding_ratio, top_padding_ratio)` tuples for fine-tuning alignment.

---

## License

This project is released under the [MIT License](LICENSE).
