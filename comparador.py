import os
import pandas as pd
from extractor import extrair_tabela_pdf
from rapidfuzz import process, fuzz


def limpar_e_converter_preco(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    
    if 'nome' in df.columns:
        df['nome'] = df['nome'].astype(str).str.strip()
    
    df['valor'] = (
        df['valor']
        .str.replace("R$", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
    )

    df['valor'] = pd.to_numeric(df['valor'], errors='coerce')
    return df

def padronizar_nomes_por_similaridade(tabelas: list, limite_score: float = 80.0) -> list:
    if len(tabelas) < 2:
        return tabelas
    
    df_referencia = tabelas[0]
    nomes_oficiais = df_referencia['nome'].tolist()

    for df_atual in tabelas[1:]:
        novos_nomes = []
        for nome_original in df_atual['nome']:
            match = process.extractOne(nome_original, nomes_oficiais, scorer=fuzz.token_sort_ratio)

            if match:
                nome_proximo, score, _ = match
                if score >= limite_score:
                    novos_nomes.append(nome_proximo)
                    continue
            
            novos_nomes.append(nome_original)

        df_atual['nome'] = novos_nomes
        return tabelas


def comparar_multiplos_vendedores(lista_arquivos: list) -> pd.DataFrame:

    tabelas_extraidas = []

    for caminho_arquivo in lista_arquivos:
        nome_vendedor = os.path.basename(caminho_arquivo).split('.')[0].capitalize()

        df_vendedor = extrair_tabela_pdf(caminho_arquivo)

        if not df_vendedor.empty:
            df_vendedor['vendedor'] = nome_vendedor
            df_vendedor = limpar_e_converter_preco(df_vendedor)
            tabelas_extraidas.append(df_vendedor)
        
    if not tabelas_extraidas:
        print("⚠️ Nenhuma tabela foi extraída com sucesso.")
        return pd.DataFrame()
    
    tabelas_alinhadas = padronizar_nomes_por_similaridade(tabelas_extraidas, limite_score=80.0)
        
    df_completo = pd.concat(tabelas_alinhadas, ignore_index=True)

    df_cruzado = df_completo.pivot_table(
        index=['nome'],
        columns='vendedor',
        values='valor',
    ).reset_index()

    df_codigos = df_completo[['nome', 'codigo']].drop_duplicates(subset='nome')
    df_cruzado = pd.merge(df_codigos, df_cruzado, on='nome', how='right')

    colunas_vendedores = [col for col in df_cruzado.columns if col not in ['codigo', 'nome']]

    if len(colunas_vendedores) >= 2:
        df_cruzado['Melhor Opção'] = df_cruzado[colunas_vendedores].idxmin(axis=1)
        
    return df_cruzado
    
if __name__ == "__main__":
    arquivos_fornecedores = [
        "tabela_ana_v2.pdf", 
        "tabela_materiais_ana_oliveira.pdf"]

    arquivos_reais = [arq for arq in arquivos_fornecedores if os.path.exists(arq)]

    if len(arquivos_reais) >= 2:
        resultado = comparar_multiplos_vendedores(arquivos_reais)
        print("\n📊 TABELA COMPARATIVA DINÂMICA:")
        print(resultado.to_string(index=False))
        try:
            resultado.to_excel("comparativo_multiplo.xlsx", index=False)
            print("\n💾 Arquivo 'comparativo_multiplo.xlsx' gerado com sucesso!")
        except PermissionError:
            print("\n❌ ERRO: Feche o arquivo 'comparativo_multiplo.xlsx' no Excel e rode novamente.")
    else:
        print(f"⚠️ Adicione pelo menos 2 PDFs válidos na pasta. Arquivos encontrados: {arquivos_reais}")
