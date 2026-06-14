import os
import json
import pandas as pd
from google import genai
from google.genai import types
from dotenv import load_dotenv
from pydantic import BaseModel


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

class Produto(BaseModel):
    codigo: str = ""
    nome: str = ""
    valor: str = ""

def extrair_tabela_pdf(caminho_pdf: str) -> pd.DataFrame:
    print(f"🔄 Enviando o arquivo '{caminho_pdf}' para análise do Gemini...")

    arquivo_upload = client.files.upload(file=caminho_pdf)

    prompt = """
    Você é um especialista em extração de dados. 
    Analise o documento fornecido e identifique a tabela de produtos.
    Extraia TODOS os produtos mapeando para o formato JSON solicitado.
    Se alguma informação (como código) estiver faltando para um produto, deixe o campo vazio.
    """

    configuracao = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=list[Produto],
        system_instruction="Retorne estritamente uma lista JSON onde cada objeto tenha as chaves exatas: 'codigo', 'nome', 'valor'."
    )

    resposta = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[arquivo_upload, prompt],
        config=configuracao
    )

    client.files.delete(name=arquivo_upload.name)

    try:
        dados_json = json.loads(resposta.text)
        df = pd.DataFrame(dados_json)
        return df
    except Exception as e:
        print(f"❌ Erro ao converter a resposta em JSON: {e}")
        print("Resposta bruta da IA:", resposta.text)
        return pd.DataFrame()
    
if __name__ == "__main__":
    arquivo_teste = "tabela_ana_v2.pdf"

    if os.path.exists(arquivo_teste):
        df_resultado = extrair_tabela_pdf(arquivo_teste)
        print("\n Dados Extraídos com Sucesso! ")
        print(df_resultado.to_string(index=False))
    else:
        print(f"\n Para testar, coloque um arquivo PDF chamado '{arquivo_teste}' nesta mesma pasta.")