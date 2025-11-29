# Arquivo: app.py
import streamlit as st
import pandas as pd
import requests
from datetime import date, datetime, time

# Configuração da página
st.set_page_config(page_title="IA Verificação", layout="centered")

# --- CSS (Mantive o seu, que está ótimo) ---
st.markdown("""
    <style>
    .custom-title {
        text-align: center;
        color: white !important;
        font-size: 3.5rem;
        font-weight: 700;
        margin-bottom: 20px;
    }
    .stButton button {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="custom-title">IA de verificação de transação</h1>', unsafe_allow_html=True)
st.markdown("---")

# --- 2. Importação em Lote (CSV) ---
st.header("📂 Importação em Lote")
uploaded_file = st.file_uploader("Arraste e solte o arquivo CSV aqui", type=["csv"])

if uploaded_file is not None:
    # A lógica de CSV é mais complexa, focaremos no manual primeiro.
    st.info("Funcionalidade de CSV conectada ao backend (requer tratamento de colunas).")

st.markdown("---")

# --- 3. Formulário Manual ---
st.header("📝 Verificação Manual")
st.write("Insira os dados da transação individualmente para verificação.")

with st.form("transaction_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        trans_date = st.date_input("Data da Transação", value=date.today())
        # ADICIONEI HORA: O modelo precisa saber a hora (tx_hour)
        trans_time = st.time_input("Hora", value=datetime.now().time())
        card_id = st.text_input("Card ID", placeholder="Ex: 1234-5678")
    
    with col2:
        amount = st.number_input("Amount (Valor)", min_value=0.0, format="%.2f")
    
    st.write("Location (Coordenadas):")
    loc_col1, loc_col2 = st.columns(2)
    with loc_col1:
        loc_x = st.number_input("Location X (Latitude)", value=0.0, format="%.6f")
    with loc_col2:
        loc_y = st.number_input("Location Y (Longitude)", value=0.0, format="%.6f")

    submitted = st.form_submit_button("Verificar Transação")

# --- 4. Lógica de Resposta (CONECTADA À API) ---
if submitted:
    # 1. Preparar os dados para enviar para o "api.py"
    payload = {
        "data": str(trans_date),  # Envia como string "2023-11-28"
        "hora": str(trans_time),  # Envia como string "15:30:00"
        "card_id": card_id,
        "amount": amount,
        "loc_x": loc_x,
        "loc_y": loc_y
    }
    
    st.info("Consultando a IA...")
    
    try:
        # 2. Enviar para a API (Rodando localmente)
        response = requests.post("http://127.0.0.1:8000/predict", json=payload)
        
        if response.status_code == 200:
            resultado = response.json()
            is_fraud = resultado["is_fraud"] # Pega o True ou False da API
            
            st.markdown("### Resultado da Análise:")
            
            if is_fraud:
                st.error(f"🚨 FRAUDE DETECTADA!")
                st.write("A IA identificou padrões de alto risco nesta transação.")
            else:
                st.success(f"✅ Transação Aprovada")
                st.write("A transação parece legítima e segura.")
        else:
            st.error("Erro na API: " + str(response.text))
            
    except Exception as e:
        st.error(f"Não foi possível conectar com a API. Verifique se o arquivo 'api.py' está rodando. Erro: {e}")
