import os
import smtplib
import pyttsx3
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

# ================= ENV =================
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

if not EMAIL_SENDER or not EMAIL_PASSWORD:
    print("⚠️ Email credentials not set")


# ================= TEXT → VOICE FILE =================
def generate_voice_file(text, filename="reminder.mp3"):
    try:
        engine = pyttsx3.init()
        engine.save_to_file(text, filename)
        engine.runAndWait()
        return filename
    except Exception as e:
        print("TTS Error:", e)
        return None


# ================= SEND EMAIL =================
def send_email(to_email: str, message: str, subject="Medication Alert", attach_voice=False):
    try:
        if not EMAIL_SENDER or not EMAIL_PASSWORD:
            print("⚠️ Email skipped (no credentials)")
            return

        # 🔹 Create email
        msg = MIMEMultipart()
        msg["From"] = EMAIL_SENDER
        msg["To"] = to_email
        msg["Subject"] = subject

        # 🔹 Add text body
        msg.attach(MIMEText(message, "plain"))

        # 🔊 OPTIONAL VOICE ATTACHMENT
        if attach_voice:
            voice_file = generate_voice_file(message)

            if voice_file and os.path.exists(voice_file):
                with open(voice_file, "rb") as f:
                    audio_part = MIMEApplication(f.read(), Name="reminder.mp3")
                    audio_part["Content-Disposition"] = 'attachment; filename="reminder.mp3"'
                    msg.attach(audio_part)

        # 🔹 Send email
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        print(f"📧 Email sent to {to_email}")

    except Exception as e:
        print("❌ Email Error:", e)