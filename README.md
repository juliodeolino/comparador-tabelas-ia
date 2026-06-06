# Comparador Inteligente de Tabelas

Aplicação em Python com Streamlit para comparar tabelas de preços em PDF de diferentes fornecedores. O projeto usa a API do Gemini para extrair os dados dos arquivos e o RapidFuzz para alinhar nomes parecidos entre as tabelas.

## Funcionalidades

- Upload de dois ou mais PDFs diretamente na interface web.
- Extração automática de produtos, códigos e valores.
- Padronização de nomes semelhantes entre fornecedores.
- Geração de tabela comparativa com a melhor opção por item.
- Download do resultado em Excel.

## Estrutura

- `app.py`: interface web em Streamlit.
- `extractor.py`: extração dos dados dos PDFs usando Gemini.
- `comparador.py`: limpeza, cruzamento e comparação das tabelas.

## Requisitos

- Python 3.10 ou superior.
- Conta/API Key do Google Gemini.
- Dependências Python:
  - `streamlit`
  - `pandas`
  - `rapidfuzz`
  - `google-genai`
  - `python-dotenv`
  - `pydantic`
  - `openpyxl`

## Instalação

1. Crie e ative um ambiente virtual, se desejar.
2. Instale as dependências:

```bash
pip install streamlit pandas rapidfuzz google-genai python-dotenv pydantic openpyxl
```

3. Crie um arquivo `.env` na raiz do projeto com sua chave da API:

```env
GOOGLE_API_KEY=sua_chave_aqui
```

## Como executar

Inicie a interface web com:

```bash
streamlit run app.py
```

Depois, abra o endereço exibido no terminal, envie dois ou mais PDFs e clique em **Iniciar Comparação de Preços**.

## Uso pelo terminal

Também é possível executar a comparação diretamente pelo arquivo `comparador.py`. Nesse modo, o script procura PDFs de exemplo configurados no próprio arquivo.

```bash
python comparador.py
```

## Saída gerada

- Tabela comparativa na interface.
- Arquivo `comparativo_fornecedores.xlsx` para download.
- Quando executado via terminal, o script pode gerar `comparativo_multiplo.xlsx`.

## Observações

- O projeto depende de acesso à API do Gemini para extrair os dados dos PDFs.
- Os arquivos temporários enviados pelo Streamlit são removidos ao final do processamento.