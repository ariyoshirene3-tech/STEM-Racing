import streamlit as st
import pandas as pd
import numpy as np

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Simulador de Ingeniería F1", layout="wide")

st.title("🏎️ Simulador de Ingeniería")
st.write("Calibración de precisión: Objetivo 1.280s.")

# --- ENTRADAS DE DATOS (BARRA LATERAL) ---
with st.sidebar:
    st.header("📊 Configuración del Auto")
    masa = st.number_input("Masa Total (gramos)", value=52.0, step=0.1)
    
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        cd = st.number_input("Arrastre (Cd)", value=0.62, step=0.01)
    with col_a2:
        area = st.number_input("Área (mm²)", value=2200.0, step=10.0)
    
    st.header("🛤️ Calibración de Pista")
    fricc = st.slider("Coeficiente de Fricción (μ)", 0.1, 1.0, 0.54)
    emp_n = st.number_input("Empuje Inicial (N)", value=8.5, step=0.1)
    dist_meta = 20.0

# --- MOTOR FÍSICO (AJUSTE FINO PARA 1.280s) ---
def ejecutar_simulacion():
    m = masa / 1000 
    a_m2 = area / 1000000 
    rho, g, dt = 1.225, 9.81, 0.001
    
    t, dist, vel = 0.0, 0.0, 0.0
    telemetria = []

    while dist < dist_meta and t < 3.0:
        # CALIBRACIÓN: 
        # Aumentamos el tiempo a 0.31s para bajar de 1.4s.
        # Ajustamos decaimiento a 0.18 para sostener la velocidad.
        if t < 0.31:
            f_thrust = emp_n * np.exp(-t / 0.18)
        else:
            f_thrust = 0.0
            
        f_drag = 0.5 * rho * (vel**2) * cd * a_m2
        f_fric = fricc * m * g
        
        acel = (f_thrust - f_drag - f_fric) / m
        vel += acel * dt
        if vel < 0.1: vel = 0.1 
        
        dist += vel * dt
        t += dt
        
        if int(t*1000) % 10 == 0:
            telemetria.append({
                "Tiempo (s)": round(t, 3),
                "Velocidad (m/s)": round(vel, 3),
                "Distancia (m)": round(dist, 3),
                "Aceleración (m/s²)": round(acel, 2)
            })
            
    return pd.DataFrame(telemetria), t

# --- EJECUCIÓN ---
df, t_final = ejecutar_simulacion()
v_max = df["Velocidad (m/s)"].max()

# --- PANEL DE RESULTADOS ---
c1, c2, c3 = st.columns(3)
c1.metric("⏱️ Tiempo Final", f"{t_final:.3f} s")
c2.metric("🚀 Vel. Máxima", f"{v_max:.2f} m/s")
c3.metric("🏁 Distancia", f"{dist_meta} m")

# --- VISUALIZACIÓN VERTICAL ---
st.subheader("📊 Telemetría de Velocidad")
st.line_chart(df.set_index("Tiempo (s)")["Velocidad (m/s)"])

st.divider()

# TABLAS Y ANÁLISIS DEBAJO DE LA GRÁFICA
col_tabla, col_analisis = st.columns([2, 1])

with col_tabla:
    st.subheader("📋 Registro de Carrera")
    st.dataframe(df, use_container_width=True, height=450)

with col_analisis:
    st.subheader("🔍 Análisis de Rendimiento")
    v_final = df['Velocidad (m/s)'].iloc[-1]
    porcentaje_inercia = (v_final / v_max) * 100
    
    st.write(f"**Estadísticas de Eficiencia:**")
    st.write(f"* **Inercia:** El auto mantiene el **{round(porcentaje_inercia, 1)}%** de su velocidad máxima.")
    st.write(f"* **Velocidad Final:** {v_final} m/s.")
    st.write(f"* **Efecto de Masa:** Los {masa}g generan la inercia necesaria para mantener la velocidad tras el empuje.")

st.divider()

# BASE FÍSICA
with st.expander("📚 Ver Fundamentos Físicos"):
    st.latex(r"F_{total} = F_{thrust}(t) - F_{drag} - F_{friction}")
    st.write("La resistencia aerodinámica (Drag) aumenta con el cuadrado de la velocidad, siendo el principal freno a altas velocidades.")