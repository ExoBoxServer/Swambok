# Email Setup

Digest email uses Gmail SMTP over SSL.

```env
EMAIL_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
SMTP_USERNAME=dahlerhouse@gmail.com
SMTP_APP_PASSWORD=
EMAIL_FROM=dahlerhouse@gmail.com
EMAIL_TO=puterthegame@gmail.com
```

Use a Gmail app password stored only in `.env`.

Test:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app test-email
```

Do not claim email success unless the SMTP server accepts the message.
