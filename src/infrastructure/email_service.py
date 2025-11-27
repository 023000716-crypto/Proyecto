
from flask_mail import Message
from flask import current_app, url_for

class EmailService:
    def send_approval_email(self, recipient_email: str, file_id: str, filename: str):
        try:
            # Genera el enlace: http://localhost:8080/approve/ID...
            approval_link = url_for('approve_file', file_id=file_id, _external=True)

            # Build a friendly HTML email with a plaintext fallback
            html_content = f"""
            <html>
              <body style="font-family: -apple-system, 'Segoe UI', Roboto, Arial; background:#f6fbfb; color:#0f1723; padding:24px;">
                <div style="max-width:680px; margin:0 auto; background:#fff; border-radius:12px; border:1px solid #e6eef1; padding:22px; box-shadow:0 10px 30px rgba(2,139,137,0.06);">
                  <h2 style="color:#028b89; margin-top:0">Acción requerida: aprobar archivo</h2>
                  <p style="color:#5b7180;">El archivo <strong>{filename}</strong> se subió y está listo para su aprobación.</p>
                  <div style="margin:20px 0; display:flex; gap:12px; align-items:center;">
                    <a href="{approval_link}" style="display:inline-block; background:linear-gradient(90deg,#0ea5a4,#028b89); color:#fff; padding:12px 18px; border-radius:8px; text-decoration:none; font-weight:600;">Aprobar y firmar</a>
                    <span style="color:#9aaab0; font-size:0.9rem">o copie/pegue este enlace en su navegador:</span>
                  </div>
                  <p style="word-break:break-all; color:#0b2530;"><small>{approval_link}</small></p>
                  <hr style="border:none; height:1px; background:#eef7f7; margin:18px 0" />
                  <p style="color:#7f9096; font-size:0.9rem;">Si no solicitó esta operación, puede ignorar este correo y el archivo no se firmará.</p>
                </div>
              </body>
            </html>
            """

            text_content = (
                f"Solicitud de firma para producción\n\n"
                f"El archivo '{filename}' ha sido subido y está en espera.\n\n"
                f"Abra para aprobar: {approval_link}\n\n"
                "Si usted no solicitó esto, ignore el mensaje."
            )

            msg = Message(
                subject=f"[Acción requerida] Aprobar: {filename}",
                recipients=[recipient_email],
                body=text_content,
                html=html_content,
            )

            current_app.mail.send(msg)
            print(f"✅ Correo enviado a {recipient_email}")
            return True

        except Exception as e:
            print(f"❌ Error enviando correo: {e}")
            return False