"""API Flask que serve o modelo de classificação do nível de obesidade."""

from flask import Flask, jsonify, request
from flask_cors import CORS

from ml.modelo import carregar_info, carregar_modelo, prever
from ml.validacao import ErroValidacao, validar_entrada


def create_app(modelo=None) -> Flask:
    """Cria a aplicação. O modelo é carregado uma única vez, na inicialização."""
    app = Flask(__name__)
    CORS(app)
    app.config["MODELO"] = modelo if modelo is not None else carregar_modelo()

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")

    @app.get("/api/modelo")
    def info_modelo():
        """Dados do modelo em uso: algoritmo, métricas e versões."""
        return jsonify(carregar_info())

    @app.post("/api/predicao")
    def predicao():
        """Recebe os dados de uma pessoa e devolve o nível de obesidade estimado.

        Por se tratar de dados de saúde, nada é armazenado nem registrado em log.
        """
        try:
            entrada = validar_entrada(request.get_json(silent=True))
        except ErroValidacao as erro:
            return jsonify(erros=erro.erros), 400
        return jsonify(prever(app.config["MODELO"], entrada))

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
