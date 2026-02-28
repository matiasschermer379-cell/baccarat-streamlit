# app_baccarat_celular_final.py
import streamlit as st
import numpy as np
from collections import Counter

# --- Configuración de la página ---
st.set_page_config(page_title="Baccarat Probabilidades", layout="centered")
st.title("🎲 Baccarat - Optimizado para Celular")

# --- 1️⃣ Número de mazos ---
num_mazos = st.slider("Número de mazos", 1, 8, 6)

# --- 2️⃣ Último ganador con botones grandes ---
st.markdown("**Último ganador:**")
col1, col2, col3 = st.columns([1,1,1])
with col1:
    if st.button("Jugador", key="btn_jugador"):
        st.session_state['ultimo_ganador'] = "Jugador"
with col2:
    if st.button("Banquero", key="btn_banquero"):
        st.session_state['ultimo_ganador'] = "Banquero"
with col3:
    if st.button("Empate", key="btn_empate"):
        st.session_state['ultimo_ganador'] = "Empate"

ultimo_ganador = st.session_state.get('ultimo_ganador', "Jugador")
st.markdown(f"Último ganador seleccionado: **{ultimo_ganador}**")

# --- 3️⃣ Cartas ya jugadas (entrada rápida) ---
valores_cartas = [1,2,3,4,5,6,7,8,9,0]  # 0 = 10,J,Q,K
cartas_texto = st.text_input(
    "Ingresa las cartas ya jugadas separadas por coma (0=10,J,Q,K)",
    ""
)
try:
    cartas_jugadas = [int(x.strip()) for x in cartas_texto.split(",") if x.strip() != ""]
except:
    cartas_jugadas = []

# --- 4️⃣ Crear mazo y quitar cartas jugadas ---
mazo = np.tile(np.repeat(valores_cartas,4), num_mazos)
for carta in cartas_jugadas:
    idx = np.where(mazo == carta)[0]
    if len(idx) > 0:
        mazo = np.delete(mazo, idx[0])

# --- 5️⃣ Ajustar número de simulaciones automáticamente ---
cartas_restantes = len(mazo)
if cartas_restantes > 200:
    num_sim = 50000
elif cartas_restantes > 100:
    num_sim = 20000
else:
    num_sim = 10000
st.markdown(f"**Simulaciones ajustadas automáticamente:** {num_sim}")

# --- 6️⃣ Función tercera carta Banquero ---
def banquero_saca(total_b, carta_jugador_3=None):
    if carta_jugador_3 is None:
        return total_b <=5
    if total_b <=2:
        return True
    elif total_b ==3:
        return carta_jugador_3 !=8
    elif total_b ==4:
        return carta_jugador_3 in [2,3,4,5,6,7]
    elif total_b ==5:
        return carta_jugador_3 in [4,5,6,7]
    elif total_b ==6:
        return carta_jugador_3 in [6,7]
    else:
        return False

# --- 7️⃣ Función para simular mano ---
def simular_mano(mazo):
    jugador = np.random.choice(mazo,2,replace=False)
    banquero = np.random.choice([c for c in mazo if c not in jugador],2,replace=False)
    total_j = jugador.sum()%10
    total_b = banquero.sum()%10

    if total_j<=5:
        carta_j3 = np.random.choice([c for c in mazo if c not in np.concatenate((jugador,banquero))])
        total_j = (total_j + carta_j3)%10
    else:
        carta_j3 = None

    if banquero_saca(total_b,carta_j3):
        carta_b3 = np.random.choice([c for c in mazo if c not in np.concatenate((jugador,banquero))])
        total_b = (total_b + carta_b3)%10

    if total_j>total_b:
        return "Jugador"
    elif total_b>total_j:
        return "Banquero"
    else:
        return "Empate"

# --- 8️⃣ Botón de cálculo grande ---
if st.button("🎯 Calcular Probabilidades"):
    with st.spinner("Simulando manos... ⏳"):
        resultados = Counter()
        for _ in range(num_sim):
            resultados[simular_mano(mazo)] += 1
        total = sum(resultados.values())
        probs = {k: round(v/total*100,2) for k,v in resultados.items()}

    st.markdown("**Probabilidades aproximadas:**")
    st.bar_chart(probs)
