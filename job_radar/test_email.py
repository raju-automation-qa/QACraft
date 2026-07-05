import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

sender = "qacraftofficial@gmail.com"      # ← your QACraft gmail
password = "elbv dpxq tmyg nolq"            # ← your app password
receiver = "maipadaraju143@gmail.com"        # ← your personal gmail

msg = MIMEMultipart("alternative")
msg["Subject"] = "QACraft Test Email ✅"
msg["From"] = sender
msg["To"] = receiver
msg.attach(MIMEText("<h1>It Works!</h1>", "html"))

try:
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, receiver, msg.as_string())
        print("✅ Email sent successfully!")
except Exception as e:
    import traceback
    print(f"❌ Failed: {e}")
    traceback.print_exc()