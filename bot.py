import os
import subprocess
import uuid
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
import img2pdf
from fpdf import FPDF

# 🔴 TOKENNI SHU YERGA QO'YING
TOKEN = "8763886725:AAG9mo6gfTLfkrmDo0K1-aTC75J672lDxN8"

image_files = []

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Fayl yuboring — PDF qilib beraman.")

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    file = await document.get_file()

    # unique filename
    ext = os.path.splitext(document.file_name)[1]
    filename = f"{uuid.uuid4()}{ext}"

    await file.download_to_drive(filename)

    pdf_path = f"{uuid.uuid4()}.pdf"

    try:
        # IMAGE
        if filename.endswith((".jpg", ".jpeg", ".png")):
            image_files.append(filename)
            await update.message.reply_text("Rasm saqlandi. /makepdf yuboring.")

        # TXT → PDF
        elif filename.endswith(".txt"):
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)

            with open(filename, "r", encoding="utf-8") as f:
                for line in f:
                    pdf.multi_cell(0, 10, line)

            pdf.output(pdf_path)
            await update.message.reply_document(open(pdf_path, "rb"))

        # DOCX / PPTX / XLSX → PDF (LibreOffice)
        elif filename.endswith((".docx", ".pptx", ".xlsx")):
            subprocess.run([
                "libreoffice",
                "--headless",
                "--convert-to",
                "pdf",
                filename
            ])

            base_name = os.path.splitext(filename)[0]
            generated_pdf = base_name + ".pdf"

            if os.path.exists(generated_pdf):
                os.rename(generated_pdf, pdf_path)
                await update.message.reply_document(open(pdf_path, "rb"))
            else:
                await update.message.reply_text("Convert bo‘lmadi.")

        else:
            await update.message.reply_text("Format qo‘llab-quvvatlanmaydi.")

    except Exception as e:
        await update.message.reply_text(f"Xatolik: {e}")

    finally:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        if os.path.exists(filename):
            os.remove(filename)

async def makepdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not image_files:
        await update.message.reply_text("Rasm yo‘q.")
        return

    pdf_path = f"{uuid.uuid4()}.pdf"

    with open(pdf_path, "wb") as f:
        f.write(img2pdf.convert(image_files))

    await update.message.reply_document(open(pdf_path, "rb"))

    for img in image_files:
        if os.path.exists(img):
            os.remove(img)

    image_files.clear()
    os.remove(pdf_path)

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("makepdf", makepdf))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))

    app.run_polling()

if __name__ == "__main__":
    main()
