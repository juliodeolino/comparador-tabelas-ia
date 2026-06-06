import streamlit as st
import pandas as pd
import os
from comparador import comparar_multiplos_vendedores

# 1. Configuração da página web
st.set_page_config(page_title="Comparador Inteligente de Tabelas", page_icon="📊", layout="wide")

st.title("📊 Comparador Inteligente de Tabelas com IA")
st.markdown("""
    Arraste e solte os PDFs de preços dos seus fornecedores/vendedores abaixo. 
    O sistema utilizará Inteligência Artificial para ler o conteúdo e alinhará produtos semelhantes automaticamente!
""")

# 2. Componente visual para Upload de múltiplos arquivos
arquivos_carregados = st.file_uploader(
    "Selecione duas ou mais tabelas em PDF", 
    type=["pdf"], 
    accept_multiple_files=True
)

if arquivos_carregados:
    # Garante que o usuário enviou pelo menos 2 arquivos para comparar
    if len(arquivos_carregados) < 2:
        st.warning("⚠️ Por favor, adicione pelo menos 2 arquivos PDF para realizar a comparação.")
    else:
        st.success(f"🔄 {len(arquivos_carregados)} arquivos carregados! Prontos para processamento.")
        
        # Botão para disparar a análise (evita chamadas desnecessárias à API a cada clique)
        if st.button("🚀 Iniciar Comparação de Preços"):
            
            caminhos_temporarios = []
            
            # Criando uma barra de progresso visual na tela
            with st.spinner("Analisando documentos com o Gemini e cruzando dados..."):
                try:
                    # Como o Streamlit lê os arquivos na memória, salvamos cópias temporárias em disco
                    # para que o nosso comparador.py consiga ler os caminhos normalmente
                    for arq in arquivos_carregados:
                        caminho_temp = os.path.join(os.getcwd(), arq.name)
                        with open(caminho_temp, "wb") as f:
                            f.write(arq.getbuffer())
                        caminhos_temporarios.append(caminho_temp)
                    
                    # Executa a nossa inteligência unificada
                    df_resultado = comparar_multiplos_vendedores(caminhos_temporarios)
                    
                    if not df_resultado.empty:
                        st.subheader("📊 Resultado da Comparação")
                        
                        # Exibe a tabela interativa lindamente na tela do navegador
                        st.dataframe(df_resultado, use_container_width=True)
                        
                        # Gera o arquivo Excel em memória para disponibilizar o botão de download
                        nome_excel = "comparativo_fornecedores.xlsx"
                        df_resultado.to_excel(nome_excel, index=False)
                        
                        with open(nome_excel, "rb") as file:
                            st.download_button(
                                label="📥 Baixar Planilha Comparativa (Excel)",
                                data=file,
                                file_name=nome_excel,
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                        st.balloons() # Efeito visual de comemoração na tela!
                    else:
                        st.error("❌ Não foi possível extrair dados válidos dos PDFs enviados.")
                        
                except Exception as e:
                    st.error(f"❌ Ocorreu um erro durante o processamento: {e}")
                    
                finally:
                    # Limpeza: Remove os arquivos temporários criados em disco após o término
                    for caminho in caminhos_temporarios:
                        if os.path.exists(caminho):
                            os.remove(caminho)