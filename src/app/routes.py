from flask import request, jsonify, render_template, current_app
from src.application.use_cases import UploadBinaryUseCase, SignBinaryUseCase, ApproveBinaryUseCase
from src.infrastructure.file_repository import FileRepository
from src.infrastructure.json_repository import JsonRepository
from src.infrastructure.email_service import EmailService
from src.domain.services import SigningService
from src.domain.models import BinaryFile

def register_routes(app):
    @app.route('/')
    def home():
        return render_template('home.html')

    @app.route('/files', methods=['GET'])
    def list_files():
        return jsonify(JsonRepository().list_records()), 200

    @app.route('/upload', methods=['POST'])
    def upload_binary():
        file = request.files['file']
        environment = request.form.get('environment', 'dev')
        
        # Usamos el correo configurado en main.py como destino
        target_email = app.config['MAIL_USERNAME']

        use_case = UploadBinaryUseCase(
            FileRepository(), 
            JsonRepository(), 
            EmailService()
        )
        
        binary = use_case.execute(file, environment, target_email)
        return jsonify(binary.to_dict())

    @app.route("/sign", methods=["POST"])
    def sign_file():
        data = request.get_json()
        use_case = SignBinaryUseCase(FileRepository(), JsonRepository(), SigningService())
        result = use_case.execute(data.get("file_id"))
        if result: return jsonify(result.to_dict()), 200
        return jsonify({"error": "Error signing"}), 500

    # --- RUTA QUE SE ABRE DESDE EL CORREO ---
    @app.route('/approve/<file_id>', methods=['GET'])
    def approve_file(file_id):
        sign_use_case = SignBinaryUseCase(FileRepository(), JsonRepository(), SigningService())
        approve_use_case = ApproveBinaryUseCase(sign_use_case)
        
        success = approve_use_case.execute(file_id)
        
        if success:
            # Styled confirmation page consistent with the new look & feel
            return """
                        <html>
                            <head>
                                <meta charset="utf-8">
                                <title>Archivo Aprobado</title>
                                <style>
                                    body{font-family: -apple-system, 'Segoe UI', Roboto, Arial; background:#f6fbfb; margin:0; padding:24px;}
                                    .card{max-width:720px;margin:36px auto;background:#fff;border-radius:12px;padding:28px;border:1px solid #e6eef1;box-shadow:0 18px 40px rgba(2,139,137,0.06);text-align:center}
                                    h1{color:#028b89;margin:0 0 10px;font-size:28px}
                                    p{color:#4f6067;margin:8px 0}
                                    a.btn{display:inline-block;margin-top:14px;background:linear-gradient(90deg,#0ea5a4,#028b89);color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none;font-weight:600}
                                </style>
                            </head>
                            <body>
                                <div class="card">
                                    <h1>✔️ Archivo aprobado y firmado</h1>
                                    <p>La aprobación fue realizada con éxito y el fichero quedó firmado para producción.</p>
                                    <p>Gracias — puede cerrar esta ventana. Si desea, vuelva al panel para ver el historial actualizado.</p>
                                    <a class="btn" href="/">Volver al panel</a>
                                </div>
                            </body>
                        </html>
                        """
        else:
            return """
                        <html>
                            <head>
                                <meta charset="utf-8">
                                <title>Error</title>
                                <style>
                                    body{font-family: -apple-system, 'Segoe UI', Roboto, Arial; background:#fff6f7;margin:0;padding:24px}
                                    .card{max-width:720px;margin:36px auto;background:#fff;border-radius:12px;padding:28px;border:1px solid #fde2e6;box-shadow:0 12px 30px rgba(230,80,95,0.04);text-align:center}
                                    h1{color:#d6404f;margin:0 0 10px;font-size:28px}
                                    p{color:#444;margin:8px 0}
                                    a.btn{display:inline-block;margin-top:14px;background:#d6404f;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none;font-weight:600}
                                </style>
                            </head>
                            <body>
                                <div class="card">
                                    <h1>❌ Error</h1>
                                    <p>El archivo no existe, no está pendiente o ya fue firmado.</p>
                                    <a class="btn" href="/">Volver al panel</a>
                                </div>
                            </body>
                        </html>
                        """
    
    @app.route('/clear', methods=['POST'])
    def clear_history():
        try:
            JsonRepository().delete_all()
            FileRepository().delete_all()
            return jsonify({"msg": "ok"}), 200
        except: return jsonify({"error": "err"}), 500