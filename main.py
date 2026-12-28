import logging
import os
import shutil

import cv2
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# (bottom_padding_ratio, top_padding_ratio) ordered from chat 1 (top) to chat 8 (bottom)
ROW_PADDINGS = [
    (0.058, 0.046),  # Chat 1
    (0.056, 0.043),  # Chat 2
    (0.054, 0.041),  # Chat 3
    (0.052, 0.039),  # Chat 4
    (0.050, 0.037),  # Chat 5
    (0.048, 0.035),  # Chat 6
    (0.046, 0.033),  # Chat 7
    (0.044, 0.032),  # Chat 8
]

BOTTOM_MARGIN_RATIO = 0.862
ROW_HEIGHT_RATIO = 0.093


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message and usage instructions."""
    if not update.message:
        return
    await update.message.reply_text(
        "Welcome to the WhatsApp Chat List Cropper Bot.\n\n"
        "Send a screenshot of an iPhone WhatsApp chat list to split it into "
        "individual conversation slices."
    )


def process_and_crop_individual_chats(image_path: str, output_dir: str) -> list[str]:
    """Crop up to 8 chat rows using calibrated vertical offsets."""
    os.makedirs(output_dir, exist_ok=True)

    img = cv2.imread(image_path)
    if img is None:
        return []

    h, w, _ = img.shape
    bottom_margin = int(h * BOTTOM_MARGIN_RATIO)
    row_height = int(h * ROW_HEIGHT_RATIO)

    slice_paths = []
    for i, (bottom_ratio, top_ratio) in enumerate(ROW_PADDINGS):
        current_row_bottom = int(bottom_margin - ((7 - i) * row_height))
        bottom_padding = int(h * bottom_ratio)
        top_padding = int(h * top_ratio)

        y_start = max(0, (current_row_bottom - row_height) + top_padding)
        y_end = min(h, current_row_bottom + bottom_padding)

        if y_end <= y_start:
            continue

        individual_chat_slice = img[y_start:y_end, 0:w]
        filepath = os.path.join(output_dir, f"chat_{i + 1:02d}.jpg")
        cv2.imwrite(filepath, individual_chat_slice)
        slice_paths.append(filepath)

    return slice_paths


async def handle_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.photo:
        return

    status_message = await update.message.reply_text(
        "Screenshot received. Cropping chat rows..."
    )
    temp_working_dir = f"workspace_{update.message.chat_id}_{update.message.message_id}"

    try:
        os.makedirs(temp_working_dir, exist_ok=True)

        photo_file = await update.message.photo[-1].get_file()
        input_file_path = os.path.join(temp_working_dir, "raw_input.jpg")
        await photo_file.download_to_drive(input_file_path)

        output_slices_dir = os.path.join(temp_working_dir, "slices")
        generated_slices = process_and_crop_individual_chats(input_file_path, output_slices_dir)

        if not generated_slices:
            await status_message.edit_text("Extraction failed. Please check the image format.")
            return

        await status_message.edit_text(
            f"Extracted {len(generated_slices)} slices. Sending..."
        )

        for slice_path in generated_slices:
            if os.path.exists(slice_path):
                with open(slice_path, "rb") as chat_img:
                    await update.message.reply_photo(photo=chat_img)

        await status_message.delete()
    except Exception as e:
        logger.error("Execution handling error: %s", e)
        try:
            await status_message.edit_text("An error occurred while processing the screenshot.")
        except Exception:
            pass
    finally:
        shutil.rmtree(temp_working_dir, ignore_errors=True)


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise EnvironmentError("Missing required environment variable: TELEGRAM_BOT_TOKEN")

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.PHOTO, handle_screenshot))

    logger.info("Telegram Screenshot Cropper Bot is running...")
    application.run_polling()


if __name__ == "__main__":
    main()
