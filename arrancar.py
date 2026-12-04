"""Arranque do servidor (F1-D7): `python <raiz>\\arrancar.py`, a partir de qualquer diretório.

O Python põe a pasta deste ficheiro no caminho de importação, por isso `app` encontra-se sempre.
A configuração vem das variáveis `SNCAP_*` ou do `.env` na raiz; o anfitrião por omissão é
127.0.0.1 e o modo de envio é o da configuração: `simulado` por omissão, ou `pre_producao`.
"""
import uvicorn

from app.core.config import carregar_config
from app.web.main import criar_app


def main() -> None:
    config = carregar_config()
    app = criar_app(config)
    uvicorn.run(app, host=config.anfitriao, port=config.porta)


if __name__ == "__main__":
    main()
