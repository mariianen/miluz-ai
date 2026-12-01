from collections import Counter
from threading import Lock


# ==========================================
# MILUZ - CUSTOMER EXPERIENCE ANALYTICS
# ==========================================

class Analytics:

    def __init__(self):

        self.total_mensagens = 0
        self.tempo_total_ms = 0.0
        self.consultas_catalogo = 0
        self.transbordos = 0
        self.intencoes = Counter()

        self.lock = Lock()

    def registrar(self, resposta, tempo_ms):

        with self.lock:

            self.total_mensagens += 1
            self.tempo_total_ms += tempo_ms

            intencao = resposta.get(
                "intencao",
                "INTENCAO_INDEFINIDA"
            )

            self.intencoes[intencao] += 1

            if resposta.get(
                "acao_api"
            ) == "consultar_catalogo_brinquedos":

                self.consultas_catalogo += 1

            if resposta.get(
                "requer_transbordo"
            ) is True:

                self.transbordos += 1

    def obter_metricas(self):

        with self.lock:

            total = self.total_mensagens

            indefinidas = self.intencoes.get(
                "INTENCAO_INDEFINIDA",
                0
            )

            reconhecidas = total - indefinidas

            tempo_medio = (
                self.tempo_total_ms / total
                if total > 0
                else 0
            )

            taxa_reconhecimento = (
                reconhecidas / total * 100
                if total > 0
                else 0
            )

            return {
                "total_mensagens": total,

                "tempo_medio_ms": round(
                    tempo_medio, 2
                ),

                "consultas_catalogo":
                    self.consultas_catalogo,

                "transbordos_solicitados":
                    self.transbordos,

                "taxa_reconhecimento": round(
                    taxa_reconhecimento, 2
                ),

                "intencoes_reconhecidas":
                    reconhecidas,

                "intencoes_indefinidas":
                    indefinidas,

                "historico_intencoes":
                    dict(self.intencoes)
            }


analytics = Analytics()
