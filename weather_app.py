"""
Dashboard Meteorológico · Open-Meteo
Streamlit + Altair
"""
import requests
import pandas as pd
import datetime as dt
import altair as alt
import streamlit as st

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  PAGE CONFIG                                                                ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
st.set_page_config(
    page_title="Dashboard Meteorológico",
    page_icon="🌤",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  THEME & CSS                                                                ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"], [class*="st-"] {
  font-family: 'Inter', sans-serif !important;
}

/* ── sidebar ── */
[data-testid="stSidebar"] {
  border-right: 1px solid rgba(255,255,255,0.06);
}
[data-testid="stSidebar"] > div:first-child {
  padding-top: 1.5rem;
}

/* ── metric cards ── */
[data-testid="metric-container"] {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 14px;
  padding: 20px 22px;
  transition: border-color 0.2s;
}
[data-testid="metric-container"]:hover {
  border-color: rgba(255,255,255,0.16);
}
[data-testid="metric-container"] label {
  font-size: 10.5px !important;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  opacity: 0.45 !important;
  font-weight: 500;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
  font-size: 28px !important;
  font-weight: 600 !important;
  letter-spacing: -0.02em;
}
[data-testid="metric-container"] [data-testid="stMetricDelta"] {
  font-size: 11.5px !important;
  opacity: 0.65;
}
[data-testid="stMetricDelta"] svg { display: none; }

/* ── chart cards ── */
.card {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.07);
  border-radius: 16px;
  padding: 22px 24px 16px 24px;
  margin-bottom: 14px;
}
.card-title {
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  opacity: 0.4;
  margin: 0 0 14px 0;
}

/* ── header ── */
.dash-title {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.03em;
  margin: 0;
  line-height: 1;
}
.dash-sub {
  font-size: 12px;
  opacity: 0.38;
  margin: 6px 0 0 0;
  letter-spacing: 0.01em;
}

/* ── badges ── */
.badge {
  display: inline-block;
  font-size: 10.5px;
  font-weight: 600;
  padding: 3px 11px;
  border-radius: 20px;
  letter-spacing: 0.04em;
  vertical-align: middle;
}
.badge-prev { background: rgba(96,165,250,0.15); color: #60a5fa; }
.badge-hist { background: rgba(52,211,153,0.15); color: #34d399; }
.badge-comb { background: rgba(192,132,252,0.15); color: #c084fc; }

/* ── divider ── */
.divider {
  border: none;
  border-top: 1px solid rgba(255,255,255,0.06);
  margin: 18px 0;
}

/* ── sidebar section label ── */
.sidebar-label {
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  opacity: 0.38;
  margin: 16px 0 6px 0;
}

#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  CONSTANTS                                                                  ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
COLS      = "temperature_2m,wind_speed_10m,wind_gusts_10m,wind_direction_10m"
C_BLUE    = "#60a5fa"
C_RED     = "#f87171"
C_GREEN   = "#34d399"
C_PURPLE  = "#c084fc"
C_AMBER   = "#fbbf24"
C_GRID    = "rgba(255,255,255,0.06)"
C_LABEL   = "#6b7280"

DIR_LABELS = ["N","NNE","NE","ENE","L","ESE","SE","SSE",
              "S","SSO","SO","OSO","O","ONO","NO","NNO"]

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  API                                                                        ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
@st.cache_data(ttl=600, show_spinner=False)
def fetch_forecast(lat, lon, start, end):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&start_date={start}&end_date={end}"
        f"&hourly={COLS}&timezone=America%2FSao_Paulo&wind_speed_unit=kn"
    )
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    return df


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_archive(lat, lon, start, end):
    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={lat}&longitude={lon}"
        f"&start_date={start}&end_date={end}"
        f"&hourly={COLS}&timezone=America%2FSao_Paulo&wind_speed_unit=kn"
    )
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    if "hourly" not in data:
        raise ValueError(data.get("reason", "Dados indisponíveis para este período."))
    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    df = df.dropna(subset=["temperature_2m"])
    return df


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  HELPERS                                                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
def to_cardinal(deg):
    if pd.isna(deg):
        return "–"
    return DIR_LABELS[int((float(deg) + 11.25) / 22.5) % 16]


def x_axis(time_series: pd.Series) -> alt.X:
    """Eixo X adaptativo com horas visíveis."""
    span = (time_series.max() - time_series.min()).total_seconds() / 3600
    if span <= 72:       # ≤ 3 dias → ticks a cada 3h
        return alt.X("time:T", axis=alt.Axis(
            format="%d/%m %Hh", labelAngle=-45,
            tickCount={"interval": "hour", "step": 3},
            grid=True, gridColor=C_GRID, labelColor=C_LABEL,
            domainColor=C_GRID, tickColor=C_GRID, titleOpacity=0,
        ))
    elif span <= 240:    # ≤ 10 dias → ticks a cada 12h
        return alt.X("time:T", axis=alt.Axis(
            format="%d/%m %Hh", labelAngle=-45,
            tickCount={"interval": "hour", "step": 12},
            grid=True, gridColor=C_GRID, labelColor=C_LABEL,
            domainColor=C_GRID, tickColor=C_GRID, titleOpacity=0,
        ))
    else:                # > 10 dias → ticks por dia
        return alt.X("time:T", axis=alt.Axis(
            format="%d/%m", labelAngle=-35,
            tickCount="day",
            grid=True, gridColor=C_GRID, labelColor=C_LABEL,
            domainColor=C_GRID, tickColor=C_GRID, titleOpacity=0,
        ))


def y_axis(**kwargs) -> alt.Y:
    return alt.Y(axis=alt.Axis(
        labelColor=C_LABEL, gridColor=C_GRID,
        domainOpacity=0, tickOpacity=0, titleOpacity=0,
    ), **kwargs)


def card(title: str, chart):
    st.markdown(
        f'<div class="card"><p class="card-title">{title}</p></div>',
        unsafe_allow_html=True,
    )
    # Altair chart rendered right after the card div (Streamlit stacks them)
    st.altair_chart(chart, use_container_width=True)


def vline_rule(t):
    """Linha vertical pontilhada para marcar a divisão real / previsão."""
    return (
        alt.Chart(pd.DataFrame({"t": [t]}))
        .mark_rule(strokeDash=[4, 4], strokeWidth=1,
                   color="rgba(255,255,255,0.2)")
        .encode(x=alt.X("t:T"))
    )


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  CHART BUILDERS                                                             ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
def chart_temp(df: pd.DataFrame, h: int = 230):
    x = x_axis(df["time"])
    return (
        alt.Chart(df)
        .mark_area(
            interpolate="monotone",
            line={"color": C_BLUE, "strokeWidth": 2},
            color=alt.Gradient(
                gradient="linear", x1=0, x2=0, y1=1, y2=0,
                stops=[
                    alt.GradientStop(color="rgba(96,165,250,0.20)", offset=0),
                    alt.GradientStop(color="rgba(96,165,250,0.01)", offset=1),
                ],
            ),
        )
        .encode(
            x=x,
            y=y_axis(shorthand="temperature_2m:Q", scale=alt.Scale(zero=False)),
            tooltip=[
                alt.Tooltip("time:T", title="Hora", format="%d/%m %H:%M"),
                alt.Tooltip("temperature_2m:Q", title="°C", format=".1f"),
            ],
        )
        .properties(height=h)
    )


def chart_wind(df: pd.DataFrame, h: int = 230,
               vel_color=C_BLUE, gust_color=C_RED):
    x = x_axis(df["time"])
    wdf = (
        df[["time", "wind_speed_10m", "wind_gusts_10m"]]
        .rename(columns={"wind_speed_10m": "Velocidade", "wind_gusts_10m": "Rajada"})
        .melt("time", var_name="série", value_name="kt")
    )
    return (
        alt.Chart(wdf)
        .mark_line(interpolate="monotone", strokeWidth=2)
        .encode(
            x=x,
            y=y_axis(shorthand="kt:Q", scale=alt.Scale(zero=True)),
            color=alt.Color(
                "série:N",
                scale=alt.Scale(domain=["Velocidade", "Rajada"],
                                range=[vel_color, gust_color]),
                legend=alt.Legend(
                    orient="top-left", labelFontSize=11,
                    labelColor=C_LABEL, symbolSize=100,
                    title=None, symbolStrokeWidth=2,
                ),
            ),
            strokeDash=alt.condition(
                alt.datum.série == "Rajada",
                alt.value([5, 3]), alt.value([1, 0]),
            ),
            tooltip=[
                alt.Tooltip("time:T", title="Hora", format="%d/%m %H:%M"),
                alt.Tooltip("série:N", title="Série"),
                alt.Tooltip("kt:Q", title="kt", format=".1f"),
            ],
        )
        .properties(height=h)
    )


def chart_dir(df: pd.DataFrame, color=C_GREEN,
              fonte_col: str | None = None, h: int = 190):
    x = x_axis(df["time"])
    ddf = df[["time", "wind_direction_10m"]].dropna().copy()
    ddf["cardinal"] = ddf["wind_direction_10m"].apply(to_cardinal)

    encode_kwargs = dict(
        x=x,
        y=alt.Y(
            "wind_direction_10m:Q",
            scale=alt.Scale(domain=[0, 360]),
            axis=alt.Axis(
                values=[0, 45, 90, 135, 180, 225, 270, 315, 360],
                labelExpr=(
                    "{'0':'N','45':'NE','90':'L','135':'SE',"
                    "'180':'S','225':'SO','270':'O','315':'NO','360':'N'}[datum.value]"
                ),
                labelColor=C_LABEL, gridColor=C_GRID,
                domainOpacity=0, tickOpacity=0, titleOpacity=0,
            ),
        ),
        tooltip=[
            alt.Tooltip("time:T", title="Hora", format="%d/%m %H:%M"),
            alt.Tooltip("wind_direction_10m:Q", title="Graus", format=".0f"),
            alt.Tooltip("cardinal:N", title="Dir."),
        ],
    )

    if fonte_col and fonte_col in ddf.columns:
        encode_kwargs["color"] = alt.Color(
            f"{fonte_col}:N",
            scale=alt.Scale(domain=["Real", "Previsão"],
                            range=[C_GREEN, C_PURPLE]),
            legend=alt.Legend(orient="top-left", labelFontSize=11,
                              labelColor=C_LABEL, symbolSize=100, title=None),
        )
    else:
        encode_kwargs["color"] = alt.value(color)

    return (
        alt.Chart(ddf)
        .mark_point(filled=True, size=40, opacity=0.8)
        .encode(**encode_kwargs)
        .properties(height=h)
    )


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  RENDER MODES                                                               ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
def render_standard(df: pd.DataFrame):
    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown('<div class="card"><p class="card-title">Temperatura (°C)</p></div>',
                    unsafe_allow_html=True)
        st.altair_chart(chart_temp(df), use_container_width=True)

        st.markdown('<div class="card"><p class="card-title">Direção do vento</p></div>',
                    unsafe_allow_html=True)
        st.altair_chart(chart_dir(df), use_container_width=True)

    with col2:
        st.markdown('<div class="card"><p class="card-title">Velocidade e rajada (kt)</p></div>',
                    unsafe_allow_html=True)
        st.altair_chart(chart_wind(df), use_container_width=True)

        # mini-tabela horária do dia mais recente
        last_day = df["time"].dt.date.max()
        today_df = df[df["time"].dt.date == last_day].copy()
        today_df["card"] = (
            today_df["wind_direction_10m"].apply(to_cardinal)
        )
        st.markdown(
            f'<div class="card"><p class="card-title">Dados hora a hora — {last_day.strftime("%d/%m")}</p></div>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            today_df[["time", "temperature_2m", "wind_speed_10m",
                       "wind_gusts_10m", "wind_direction_10m", "card"]]
            .rename(columns={
                "time": "Hora", "temperature_2m": "Temp °C",
                "wind_speed_10m": "Vento kt", "wind_gusts_10m": "Rajada kt",
                "wind_direction_10m": "Dir °", "card": "Dir.",
            })
            .assign(**{"Hora": lambda d: d["Hora"].dt.strftime("%H:%M")})
            .reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
            height=230,
        )


def render_combined(df_real: pd.DataFrame, df_fc: pd.DataFrame):
    ultimo = df_real["time"].max()
    df_fc_trim = df_fc[df_fc["time"] > ultimo].copy()
    vl = vline_rule(ultimo)

    # --- Temperatura combinada ---
    x_all = x_axis(pd.concat([df_real["time"], df_fc_trim["time"]]))

    temp_real = (
        alt.Chart(df_real)
        .mark_area(interpolate="monotone",
                   line={"color": C_BLUE, "strokeWidth": 2},
                   color=alt.Gradient(
                       gradient="linear", x1=0, x2=0, y1=1, y2=0,
                       stops=[alt.GradientStop(color="rgba(96,165,250,0.20)", offset=0),
                              alt.GradientStop(color="rgba(96,165,250,0.01)", offset=1)]))
        .encode(
            x=x_all,
            y=y_axis(shorthand="temperature_2m:Q", scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("time:T", title="Hora", format="%d/%m %H:%M"),
                     alt.Tooltip("temperature_2m:Q", title="Real °C", format=".1f")],
        )
    )
    temp_fc = (
        alt.Chart(df_fc_trim)
        .mark_line(interpolate="monotone", strokeWidth=2,
                   color=C_PURPLE, strokeDash=[5, 3])
        .encode(
            x=x_all,
            y=y_axis(shorthand="temperature_2m:Q", scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("time:T", title="Hora", format="%d/%m %H:%M"),
                     alt.Tooltip("temperature_2m:Q", title="Previsão °C", format=".1f")],
        )
    )

    # --- Vento combinado ---
    def wind_combined(df_src, vel_c, dashed=False):
        wdf = (
            df_src[["time","wind_speed_10m","wind_gusts_10m"]]
            .rename(columns={"wind_speed_10m":"Velocidade","wind_gusts_10m":"Rajada"})
            .melt("time", var_name="série", value_name="kt")
        )
        return (
            alt.Chart(wdf)
            .mark_line(interpolate="monotone", strokeWidth=2)
            .encode(
                x=x_all,
                y=y_axis(shorthand="kt:Q", scale=alt.Scale(zero=True)),
                color=alt.Color("série:N",
                    scale=alt.Scale(domain=["Velocidade","Rajada"],
                                    range=[vel_c, C_RED]),
                    legend=alt.Legend(orient="top-left", labelFontSize=11,
                                      labelColor=C_LABEL, symbolSize=100,
                                      title=None, symbolStrokeWidth=2)),
                strokeDash=alt.condition(
                    alt.datum.série == "Rajada",
                    alt.value([5,3]), alt.value([5,3] if dashed else [1,0])),
                tooltip=[alt.Tooltip("time:T", title="Hora", format="%d/%m %H:%M"),
                         alt.Tooltip("série:N"),
                         alt.Tooltip("kt:Q", title="kt", format=".1f")],
            )
        )

    # --- Direção combinada ---
    dir_real = df_real[["time","wind_direction_10m"]].dropna().copy()
    dir_real["fonte"] = "Real"
    dir_fc_d = df_fc_trim[["time","wind_direction_10m"]].dropna().copy()
    dir_fc_d["fonte"] = "Previsão"
    dir_all = pd.concat([dir_real, dir_fc_d], ignore_index=True)
    dir_all["cardinal"] = dir_all["wind_direction_10m"].apply(to_cardinal)

    dir_chart_comb = (
        alt.Chart(dir_all)
        .mark_point(filled=True, size=40, opacity=0.8)
        .encode(
            x=x_all,
            y=alt.Y("wind_direction_10m:Q", scale=alt.Scale(domain=[0,360]),
                axis=alt.Axis(
                    values=[0,45,90,135,180,225,270,315,360],
                    labelExpr="{'0':'N','45':'NE','90':'L','135':'SE','180':'S','225':'SO','270':'O','315':'NO','360':'N'}[datum.value]",
                    labelColor=C_LABEL, gridColor=C_GRID,
                    domainOpacity=0, tickOpacity=0, titleOpacity=0)),
            color=alt.Color("fonte:N",
                scale=alt.Scale(domain=["Real","Previsão"],
                                range=[C_GREEN, C_PURPLE]),
                legend=alt.Legend(orient="top-left", labelFontSize=11,
                                  labelColor=C_LABEL, symbolSize=100, title=None)),
            tooltip=[alt.Tooltip("time:T", title="Hora", format="%d/%m %H:%M"),
                     alt.Tooltip("wind_direction_10m:Q", title="Graus", format=".0f"),
                     alt.Tooltip("cardinal:N", title="Dir."),
                     alt.Tooltip("fonte:N", title="Fonte")],
        )
    )

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        st.markdown('<div class="card"><p class="card-title">Temperatura (°C) — real + previsão</p></div>',
                    unsafe_allow_html=True)
        st.altair_chart(
            alt.layer(temp_real, temp_fc, vl).properties(height=230),
            use_container_width=True,
        )
        st.markdown('<div class="card"><p class="card-title">Direção do vento — real + previsão</p></div>',
                    unsafe_allow_html=True)
        st.altair_chart(
            alt.layer(dir_chart_comb, vl).properties(height=190),
            use_container_width=True,
        )
    with col2:
        st.markdown('<div class="card"><p class="card-title">Velocidade e rajada (kt) — real + previsão</p></div>',
                    unsafe_allow_html=True)
        st.altair_chart(
            alt.layer(wind_combined(df_real, C_BLUE), wind_combined(df_fc_trim, C_PURPLE, dashed=True), vl)
            .properties(height=230),
            use_container_width=True,
        )
        # legenda da linha divisória
        st.markdown(f"""
        <div style="font-size:11px; opacity:0.4; margin-top:6px; padding-left:4px;">
          ┄┄  Linha divisória: último dado real ({ultimo.strftime('%d/%m %H:%M')})
          <br>— Azul/verde = real &nbsp;·&nbsp; Roxo = previsão
        </div>
        """, unsafe_allow_html=True)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  SIDEBAR                                                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
with st.sidebar:
    st.markdown("## 🌤 Meteorológico")
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    st.markdown('<p class="sidebar-label">Visualização</p>', unsafe_allow_html=True)
    modo = st.radio(
        label="modo",
        options=["Previsão", "Histórico", "Combinado"],
        label_visibility="collapsed",
    )

    st.markdown('<p class="sidebar-label">Localização</p>', unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        lat = st.number_input("Lat", value=-3.62778, format="%.4f", step=0.01,
                              label_visibility="visible")
    with col_b:
        lon = st.number_input("Lon", value=-38.72778, format="%.4f", step=0.01,
                              label_visibility="visible")

    today = dt.date.today()

    st.markdown('<p class="sidebar-label">Período</p>', unsafe_allow_html=True)

    if modo == "Previsão":
        start_date = st.date_input("Início", value=today,
                                   min_value=today,
                                   max_value=today + dt.timedelta(days=15))
        end_date   = st.date_input("Fim",    value=today + dt.timedelta(days=6),
                                   min_value=today,
                                   max_value=today + dt.timedelta(days=15))
        hist_start = None

    elif modo == "Histórico":
        start_date = st.date_input("Início", value=today - dt.timedelta(days=7),
                                   min_value=today - dt.timedelta(days=365 * 5),
                                   max_value=today)
        end_date   = st.date_input("Fim",    value=today,
                                   min_value=today - dt.timedelta(days=365 * 5),
                                   max_value=today)
        hist_start = None
        if end_date == today:
            st.caption("⚠️ Dados de hoje podem estar incompletos.")

    else:  # Combinado
        hist_start = st.date_input("Histórico desde", value=today - dt.timedelta(days=2),
                                   min_value=today - dt.timedelta(days=365 * 5),
                                   max_value=today)
        start_date = hist_start
        end_date   = today + dt.timedelta(days=6)
        st.caption(f"Real: {hist_start} → hoje\nPrevisão: hoje → +6 dias")

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    consultar = st.button("↗ Consultar", use_container_width=True, type="primary")
    st.markdown(
        '<p style="font-size:10px;opacity:0.28;margin-top:10px;text-align:center;">'
        'Open-Meteo · CC BY 4.0</p>',
        unsafe_allow_html=True,
    )


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  HEADER                                                                     ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
BADGE = {
    "Previsão":  '<span class="badge badge-prev">Previsão</span>',
    "Histórico": '<span class="badge badge-hist">Histórico</span>',
    "Combinado": '<span class="badge badge-comb">Combinado</span>',
}

st.markdown(f"""
<div style="display:flex; align-items:center; gap:10px; margin-bottom:2px;">
  <p class="dash-title">Dashboard Meteorológico</p>
  {BADGE[modo]}
</div>
<p class="dash-sub">{lat:.4f}°, {lon:.4f} &nbsp;·&nbsp; {start_date} → {end_date}</p>
<hr class="divider">
""", unsafe_allow_html=True)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  DATA LOAD                                                                  ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
ck = f"{modo}|{lat}|{lon}|{start_date}|{end_date}"

if st.session_state.get("_ck") != ck or consultar:
    with st.spinner("Carregando..."):
        try:
            if modo == "Previsão":
                df      = fetch_forecast(lat, lon, str(start_date), str(end_date))
                df_real = df_fc = None
            elif modo == "Histórico":
                df      = fetch_archive(lat, lon, str(start_date), str(end_date))
                df_real = df_fc = None
            else:
                df_real = fetch_archive(lat, lon, str(hist_start), str(today))
                df_fc   = fetch_forecast(lat, lon, str(today), str(today + dt.timedelta(days=6)))
                df      = pd.concat([df_real, df_fc], ignore_index=True).sort_values("time")

            st.session_state.update(
                _ck=ck, _df=df, _df_real=df_real, _df_fc=df_fc, _err=None
            )
        except Exception as exc:
            st.session_state.update(_err=str(exc), _df=None)

if st.session_state.get("_err"):
    st.error(f"Erro: {st.session_state['_err']}")
    st.stop()

if st.session_state.get("_df") is None:
    st.info("Configure os parâmetros e clique em **↗ Consultar**.")
    st.stop()

df      = st.session_state["_df"]
df_real = st.session_state.get("_df_real")
df_fc   = st.session_state.get("_df_fc")


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  METRICS                                                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
avg_temp  = df["temperature_2m"].mean()
max_temp  = df["temperature_2m"].max()
min_temp  = df["temperature_2m"].min()
avg_wind  = df["wind_speed_10m"].mean()
max_gust  = df["wind_gusts_10m"].max()  if "wind_gusts_10m"   in df.columns else None
last_dir  = (df["wind_direction_10m"].dropna().iloc[-1]
             if "wind_direction_10m" in df.columns
             and not df["wind_direction_10m"].dropna().empty else None)
last_temp = df["temperature_2m"].dropna().iloc[-1]

m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    st.metric("Temp. atual",   f"{last_temp:.1f} °C")
with m2:
    st.metric("Temp. média",   f"{avg_temp:.1f} °C",
              delta=f"↓{min_temp:.1f}° ↑{max_temp:.1f}°")
with m3:
    st.metric("Vento médio",   f"{avg_wind:.1f} kt")
with m4:
    st.metric("Rajada máx.",   f"{max_gust:.1f} kt" if max_gust is not None else "–")
with m5:
    st.metric("Direção atual",
              f"{last_dir:.0f}°" if last_dir is not None else "–",
              delta=to_cardinal(last_dir))

st.markdown("<br>", unsafe_allow_html=True)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  CHARTS                                                                     ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
if modo == "Combinado":
    render_combined(df_real, df_fc)
else:
    render_standard(df)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  RAW DATA                                                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
with st.expander("📋 Dados brutos completos"):
    st.dataframe(
        df.rename(columns={
            "time": "Hora", "temperature_2m": "Temp °C",
            "wind_speed_10m": "Vento kt", "wind_gusts_10m": "Rajada kt",
            "wind_direction_10m": "Direção °",
        }),
        use_container_width=True,
        hide_index=True,
    )
    st.caption(f"{len(df)} registros · open-meteo.com")
