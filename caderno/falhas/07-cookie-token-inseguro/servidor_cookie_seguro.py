
import ssl
import threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Localizar a raiz do projeto
RAIZ = Path(__file__).resolve().parents[3]

CERTIFICADO = RAIZ / "servidor/certificados/fullchain.crt"
CHAVE = RAIZ / "servidor/certificados/private/server.key"


class CookieHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        seguro = self.server.is_https
        cookie = self.headers.get("Cookie", "Nenhum cookie recebido")

        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")

            if seguro:
                self.send_header(
                    "Set-Cookie",
                    "lab_session=usuario-ficticio; Path=/; "
                    "Secure; HttpOnly; SameSite=Lax"
                )

            self.end_headers()

            pagina = """
            <html>
            <body>
                <h1>Laboratorio de Cookies Seguros</h1>
                <p>Cookie experimental configurado.</p>
                <p id="resultado"></p>
                <script>
                    document.getElementById("resultado").textContent =
                        document.cookie || "Cookie nao acessivel por JavaScript";
                </script>
            </body>
            </html>
            """

            self.wfile.write(pagina.encode("utf-8"))

        elif self.path == "/verificar":
            protocolo = "HTTPS" if seguro else "HTTP"

            print(f"{protocolo} - Cookie recebido: {cookie}")

            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()

            self.wfile.write(
                f"{protocolo} - Cookie recebido: {cookie}".encode("utf-8")
            )

        else:
            self.send_error(404)


def iniciar_http():
    servidor = ThreadingHTTPServer(
        ("127.0.0.1", 8081),
        CookieHandler
    )
    servidor.is_https = False
    servidor.serve_forever()


def iniciar_https():
    servidor = ThreadingHTTPServer(
        ("127.0.0.1", 8443),
        CookieHandler
    )
    servidor.is_https = True

    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    contexto.minimum_version = ssl.TLSVersion.TLSv1_3
    contexto.load_cert_chain(
        certfile=str(CERTIFICADO),
        keyfile=str(CHAVE)
    )

    servidor.socket = contexto.wrap_socket(
        servidor.socket,
        server_side=True
    )

    servidor.serve_forever()


threading.Thread(target=iniciar_http, daemon=True).start()

print("Servidor HTTP:  http://127.0.0.1:8081")
print("Servidor HTTPS: https://portal.clinica-aurora.lab:8443")
print("Cookies protegidos habilitados no HTTPS.")

iniciar_https()
