from http.server import BaseHTTPRequestHandler, HTTPServer
from html import escape


class ServidorExperimental(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")

            # Cookie propositalmente sem Secure e HttpOnly
            self.send_header(
                "Set-Cookie",
                "lab_session=usuario-ficticio; Path=/"
            )

            self.end_headers()

            pagina = """
            <html>
                <body>
                    <h1>Laboratorio de Cookies</h1>
                    <p>Cookie experimental enviado por HTTP.</p>
                    <a href="/verificar">Verificar cookie recebido</a>
                </body>
            </html>
            """

            self.wfile.write(pagina.encode("utf-8"))

        elif self.path == "/verificar":
            cookie = self.headers.get("Cookie", "Nenhum cookie recebido")

            print("Cookie recebido:", cookie)

            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()

            resposta = f"Cookie recebido: {escape(cookie)}"
            self.wfile.write(resposta.encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()


servidor = HTTPServer(("127.0.0.1", 8080), ServidorExperimental)

print("Servidor experimental iniciado.")
print("Acesse: http://127.0.0.1:8080")

servidor.serve_forever()