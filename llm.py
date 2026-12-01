
import os
import time
import json
import httpx

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors


# ==========================================
# MILUZ - CAMADA DE INTEGRAÇÃO COM LLM
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

MODELO = "gemini-4-hydrogen"

MAX_TENTATIVAS = 3


# ==========================================
# CARREGAMENTO DOS PROMPTS
# ==========================================

SYSTEM_PROMPT = (
    BASE_DIR / "system_prompt.txt"
).read_text(encoding="utf-8")

AGENT_ASSIST_PROMPT = (
    BASE_DIR / "agent_assist_prompt.txt"
).read_text(encoding="utf-8")

PROMPTS = {
    "CLASSIFICACAO": SYSTEM_PROMPT,
    "AGENT_ASSIST": AGENT_ASSIST_PROMPT
}


# ==========================================
# CONFIGURAÇÃO DO CLIENTE GEMINI
# ==========================================

client = None

if API_KEY:

    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(
            timeout=10000,
            retry_options=types.HttpRetryOptions(
                attempts=1
            )
        )
    )


def gemini_configurado():

    return client is not None


# ==========================================
# CONSULTA AO GEMINI
# ==========================================

def consultar_gemini(
    mensagem,
    finalidade="CLASSIFICACAO"
):

    if finalidade not in PROMPTS:

        raise ValueError(
            "Finalidade de IA inválida."
        )

    if not gemini_configurado():

        print(
            "[LOG] Gemini não configurado. "
            "Fallback local disponível."
        )

        return None

    prompt_selecionado = PROMPTS[finalidade]

    for tentativa in range(MAX_TENTATIVAS):

        try:

            resposta = client.models.generate_content(

                model=MODELO,

                contents=mensagem,

                config=types.GenerateContentConfig(

                    system_instruction=prompt_selecionado,

                    temperature=0.2,

                    response_mime_type="application/json"
                )
            )

            resultado = json.loads(resposta.text)

            if not isinstance(resultado, dict):
                return None

            # Validação específica do classificador

            if finalidade == "CLASSIFICACAO":

                intencao = resultado.get("intencao")

                if not isinstance(intencao, str):
                    return None

                intencao = (
                    intencao.strip()
                    .strip("[]")
                    .strip()
                    .upper()
                )

                if not intencao:
                    return None

                resultado["intencao"] = intencao

            # Validação específica do Agent Assist

            elif finalidade == "AGENT_ASSIST":

                resumo = resultado.get(
                    "resumo_solicitacao"
                )

                resposta_cliente = resultado.get(
                    "resposta_cliente"
                )

                if not isinstance(resumo, str):
                    return None

                if not isinstance(resposta_cliente, str):
                    return None

                if not resumo.strip():
                    return None

                if not resposta_cliente.strip():
                    return None

                resultado = {
                    "resumo_solicitacao": resumo.strip(),
                    "resposta_cliente": resposta_cliente.strip()
                }

            return resultado

        except errors.APIError as erro:

            codigo = erro.code

            print(f"[LOG] Erro HTTP: {codigo}")

            if codigo in (500, 502, 503, 504):

                if tentativa < MAX_TENTATIVAS - 1:

                    intervalo = 2 ** tentativa

                    print(
                        "[LOG] Instabilidade temporária. "
                        f"Nova tentativa em {intervalo}s."
                    )

                    time.sleep(intervalo)

                    continue

            elif codigo == 429:

                print(
                    "[LOG] Limite da API atingido."
                )

            elif codigo == 404:

                print(
                    "[LOG] Modelo não encontrado."
                )

            elif codigo in (401, 403):

                print(
                    "[LOG] Falha de autenticação ou acesso."
                )

            break

        except (httpx.TimeoutException, TimeoutError):

            print(
                "[LOG] Tempo limite do Gemini excedido."
            )

            break

        except httpx.RequestError:

            print(
                "[LOG] Falha de conexão com Gemini."
            )

            break

        except (ValueError, TypeError):

            print(
                "[LOG] Resposta JSON inválida."
            )

            break

    print("[LOG] Gemini indisponível.")

    return None


# ==========================================
# TESTE DE RESILIÊNCIA
# ==========================================

if __name__ == "__main__":

    print("=" * 45)
    print("MILUZ - Teste de Resiliência")
    print("=" * 45)

    print(
        "Gemini configurado:",
        gemini_configurado()
    )

    resultado = consultar_gemini(
        "Bom dia!",
        finalidade="CLASSIFICACAO"
    )

    if resultado is not None:

        print(json.dumps(
            resultado,
            ensure_ascii=False,
            indent=4
        ))

    else:

        print(
            "Gemini indisponível. "
            "Fallback local necessário."
        )
