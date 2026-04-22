FROM python:3.11-slim

# LibreOffice install
RUN apt-get update && apt-get install -y \
    libreoffice \
    libreoffice-writer \
    libreoffice-calc \
    libreoffice-impress \
    && apt-get clean

# Work dir
WORKDIR /app

# Copy files
COPY . .

# Install python packages
RUN pip install --no-cache-dir -r requirements.txt

# Run bot
CMD ["python", "bot.py"]