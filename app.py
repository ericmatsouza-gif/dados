"""
Explorador SIDRA — Casimiro de Abreu
Busca qualquer dado disponível no IBGE SIDRA para o município.
"""

import streamlit as st
import requests
import pandas as pd
import json
import time
from datetime import datetime

# ─── Configuração da página ───────────────────────────────────────
st.set_page_config(
    page_title="SIDRA · Casimiro de Abreu",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Constantes ───────────────────────────────────────────────────
COD_MUNICIPIO = "3301306"  # Casimiro de Abreu – RJ
BASE_SIDRA    = "https://servicodados.ibge.gov.br/api/v3/agregados"
BASE_V1       = "https://servicodados.ibge.gov.br/api/v1"
HEADERS       = {"Accept": "application/json", "User-Agent": "SIDRAExplorer/1.0"}

# ─── Estilo ───────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }

    .main-title {
        font-size: 2rem; font-weight: 700;
        color: #e6edf3; letter-spacing: -0.02em;
        margin-bottom: 0;
    }
    .sub {
        color: #7d8590; font-size: .9rem; margin-top: .2rem;
    }
    .result-box {
        background: #161b22;
        border: 1px solid #3fb950;
        border-left: 4px solid #3fb950;
        border-radius: 8px;
        padding: 1.4rem 1.6rem;
        margin: 1rem 0;
    }
    .result-indicator {
        color: #7d8590; font-size: .8rem;
        text-transform: uppercase; letter-spacing: .08em;
        margin-bottom: .4rem;
    }
    .result-value {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 2.4rem; font-weight: 600;
        color: #3fb950; line-height: 1;
    }
    .result-desc {
        color: #e6edf3; font-size: 1rem;
        margin-top: .5rem; line-height: 1.5;
    }
    .result-meta {
        font-family: 'IBM Plex Mono', monospace;
        font-size: .72rem; color: #4d5562;
        margin-top: .8rem; border-top: 1px solid #21262d;
        padding-top: .6rem; line-height: 1.8;
    }
    .tag-box {
        display: inline-block;
        background: #1a3a23; color: #3fb950;
        border-radius: 4px; padding: .1rem .5rem;
        font-size: .75rem; margin: .1rem;
        font-family: 'IBM Plex Mono', monospace;
    }
    .info-box {
        background: #161b22; border: 1px solid #21262d;
        border-radius: 8px; padding: 1rem 1.2rem;
        font-size: .85rem; color: #7d8590;
    }
    .stTextInput > div > div > input {
        background: #161b22 !important;
        border: 1px solid #21262d !important;
        color: #e6edf3 !important;
        font-family: 'IBM Plex Sans', sans-serif !important;
        font-size: 1rem !important;
        border-radius: 6px !important;
        padding: .7rem 1rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #3fb950 !important;
        box-shadow: 0 0 0 1px #3fb950 !important;
    }
    .stButton > button {
        background: #3fb950 !important; color: #0d1117 !important;
        font-weight: 600 !important; border: none !important;
        border-radius: 6px !important; padding: .6rem 1.5rem !important;
    }
    [data-testid="stExpander"] {
        background: #161b22 !important;
        border: 1px solid #21262d !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── Funções de API ───────────────────────────────────────────────

@st.cache_data(ttl=3600)
def buscar_pesquisas():
    """Lista todas as pesquisas do SIDRA."""
    try:
        r = requests.get(f"{BASE_SIDRA}", headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return []

@st.cache_data(ttl=3600)
def buscar_tabelas_pesquisa(id_pesquisa: str):
    """Lista tabelas de uma pesquisa."""
    try:
        r = requests.get(f"{BASE_SIDRA}?acervo={id_pesquisa}", headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()
    except:
        return []

@st.cache_data(ttl=3600)
def buscar_metadados_tabela(tabela: str):
    """Metadados completos de uma tabela SIDRA."""
    try:
        r = requests.get(f"{BASE_SIDRA}/{tabela}/metadados", headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return None

@st.cache_data(ttl=3600)
def buscar_variaveis_tabela(tabela: str):
    """Lista variáveis disponíveis numa tabela."""
    try:
        r = requests.get(f"{BASE_SIDRA}/{tabela}/variaveis", headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()
    except:
        return []

@st.cache_data(ttl=3600)
def buscar_periodos_tabela(tabela: str):
    """Lista períodos disponíveis numa tabela."""
    try:
        r = requests.get(f"{BASE_SIDRA}/{tabela}/periodos", headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()
    except:
        return []

@st.cache_data(ttl=600)
def consultar_dado(tabela: str, variavel: str, periodo: str = "last 1"):
    """Consulta dado específico para Casimiro de Abreu."""
    periodo_enc = periodo.replace(" ", "%20")
    url = f"{BASE_SIDRA}/{tabela}/periodos/{periodo_enc}/variaveis/{variavel}?localidades=N6[{COD_MUNICIPIO}]&formato=json"
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        data = r.json()
        resultados = []
        for bloco in data:
            nome_var = bloco.get("variavel", "")
            unidade  = bloco.get("unidade", "")
            for res in bloco.get("resultados", []):
                classificacoes = res.get("classificacoes", [])
                for serie in res.get("series", []):
                    loc = serie.get("localidade", {})
                    serie_dados = serie.get("serie", {})
                    for per, val in serie_dados.items():
                        resultados.append({
                            "variavel": nome_var,
                            "unidade": unidade,
                            "periodo": per,
                            "valor": val,
                            "municipio": loc.get("nome", "Casimiro de Abreu"),
                            "url": url,
                        })
        return resultados, url
    except requests.exceptions.HTTPError as e:
        return None, url
    except Exception as e:
        return None, url

@st.cache_data(ttl=3600)
def pesquisar_tabelas_por_texto(termo: str):
    """Pesquisa tabelas no SIDRA pelo nome."""
    termo_lower = termo.lower()
    try:
        r = requests.get(f"{BASE_SIDRA}", headers=HEADERS, timeout=15)
        r.raise_for_status()
        todas = r.json()
        encontradas = []
        for pesquisa in todas:
            nome_pesq = pesquisa.get("nome", "")
            for tabela in pesquisa.get("agregados", []):
                nome_tab = tabela.get("nome", "").lower()
                if any(p in nome_tab for p in termo_lower.split()):
                    encontradas.append({
                        "pesquisa": nome_pesq,
                        "tabela_id": str(tabela.get("id", "")),
                        "tabela_nome": tabela.get("nome", ""),
                    })
        return encontradas
    except Exception as e:
        return []

def formatar_valor(val: str, unidade: str) -> str:
    if not val or val in ["...", "-", "X", "C"]:
        return val or "—"
    try:
        n = float(val.replace(",", "."))
        if "%" in unidade or "taxa" in unidade.lower():
            return f"{n:,.2f}%".replace(",", "X").replace(".", ",").replace("X", ".")
        elif n == int(n) and abs(n) < 1e12:
            return f"{int(n):,}".replace(",", ".")
        else:
            return f"{n:,.4f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return val

# ─── Interface ────────────────────────────────────────────────────

st.markdown('<p class="main-title">🔍 Explorador SIDRA</p>', unsafe_allow_html=True)
st.markdown('<p class="sub">Casimiro de Abreu · RJ · Cód. 3301306 — Qualquer dado disponível no IBGE</p>', unsafe_allow_html=True)

st.markdown("---")

# ─── Abas ─────────────────────────────────────────────────────────
aba1, aba2, aba3 = st.tabs(["🔎 Buscar por tema", "📋 Consultar tabela direta", "ℹ️ Como usar"])

# ════════════════════════════════════════════════════════════════
# ABA 1 — Busca por texto
# ════════════════════════════════════════════════════════════════
with aba1:
    st.markdown("### Digite o que você quer buscar")
    st.markdown(
        '<div class="info-box">Exemplos: <b>criança escola</b> · <b>analfabetismo</b> · '
        '<b>renda domicílio</b> · <b>saneamento</b> · <b>mortalidade</b> · <b>emprego</b></div>',
        unsafe_allow_html=True
    )
    st.markdown("")

    col_input, col_btn = st.columns([4, 1])
    with col_input:
        termo = st.text_input(
            "Buscar no SIDRA",
            placeholder="Ex: frequência escolar criança, analfabetismo, renda...",
            label_visibility="collapsed"
        )
    with col_btn:
        buscar = st.button("Buscar", use_container_width=True)

    # Sugestões rápidas
    st.markdown("**Sugestões rápidas:**")
    sugestoes = [
        "escola", "alfabetização", "renda", "trabalho",
        "saúde", "saneamento", "domicílio", "raça", "idade"
    ]
    cols = st.columns(len(sugestoes))
    for i, s in enumerate(sugestoes):
        if cols[i].button(s, key=f"sug_{s}"):
            termo = s
            buscar = True

    if buscar and termo:
        with st.spinner(f'Pesquisando "{termo}" no SIDRA...'):
            resultados = pesquisar_tabelas_por_texto(termo)

        if not resultados:
            st.warning(f"Nenhuma tabela encontrada com o termo **{termo}**. Tente palavras mais simples.")
        else:
            st.success(f"**{len(resultados)} tabelas encontradas.** Clique em uma para consultar os dados de Casimiro de Abreu.")
            st.markdown("")

            for i, tab in enumerate(resultados[:30]):
                with st.expander(f"📊 Tabela {tab['tabela_id']} — {tab['tabela_nome']}", expanded=(i==0)):
                    st.markdown(f"**Pesquisa:** {tab['pesquisa']}")
                    st.markdown(f"**Tabela ID:** `{tab['tabela_id']}`")

                    col_a, col_b = st.columns([3, 1])
                    with col_a:
                        variaveis = buscar_variaveis_tabela(tab["tabela_id"])
                        if variaveis:
                            opcoes_var = {f"{v['id']} — {v['nome']}": str(v['id']) for v in variaveis}
                            var_escolhida_label = st.selectbox(
                                "Escolha a variável",
                                list(opcoes_var.keys()),
                                key=f"var_{tab['tabela_id']}_{i}"
                            )
                            var_id = opcoes_var[var_escolhida_label]
                        else:
                            st.info("Sem variáveis listadas — use a aba 'Consultar tabela direta'")
                            var_id = None

                    with col_b:
                        periodos = buscar_periodos_tabela(tab["tabela_id"])
                        if periodos:
                            opcoes_per = [p.get("literals", [str(p.get("id",""))])[0] if "literals" in p else str(p.get("id","")) for p in periodos[-10:]]
                            opcoes_per = list(dict.fromkeys(opcoes_per))[:10]
                            opcoes_per.reverse()
                            opcoes_per_final = ["Mais recente"] + opcoes_per
                        else:
                            opcoes_per_final = ["Mais recente"]

                        per_escolhido = st.selectbox(
                            "Período",
                            opcoes_per_final,
                            key=f"per_{tab['tabela_id']}_{i}"
                        )
                        periodo_real = "last 1" if per_escolhido == "Mais recente" else per_escolhido

                    if var_id and st.button(
                        f"📥 Buscar dado em Casimiro de Abreu",
                        key=f"btn_{tab['tabela_id']}_{i}"
                    ):
                        with st.spinner("Consultando SIDRA..."):
                            dados, url_usada = consultar_dado(tab["tabela_id"], var_id, periodo_real)

                        if dados:
                            for d in dados:
                                val_fmt = formatar_valor(d["valor"], d["unidade"])
                                st.markdown(f"""
                                <div class="result-box">
                                    <div class="result-indicator">Resultado · {d['municipio']} · Casimiro de Abreu</div>
                                    <div class="result-value">{val_fmt}</div>
                                    <div class="result-desc">{d['variavel']}</div>
                                    <div class="result-meta">
                                        📅 <strong>Período:</strong> {d['periodo']}<br>
                                        📏 <strong>Unidade:</strong> {d['unidade'] or 'não informada'}<br>
                                        📋 <strong>Tabela SIDRA:</strong> {tab['tabela_id']} — {tab['tabela_nome']}<br>
                                        🔗 <strong>Fonte:</strong> IBGE — SIDRA<br>
                                        <a href="{url_usada}" target="_blank" style="color:#3fb950">Ver no SIDRA ↗</a>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                        else:
                            st.warning(
                                "Dado não disponível para Casimiro de Abreu nesta tabela/variável. "
                                "Isso é normal — nem todas as tabelas têm desagregação municipal."
                            )
                            st.code(url_usada, language=None)

# ════════════════════════════════════════════════════════════════
# ABA 2 — Consulta direta por número de tabela
# ════════════════════════════════════════════════════════════════
with aba2:
    st.markdown("### Consultar tabela por número")
    st.markdown(
        '<div class="info-box">Se você já sabe o número da tabela SIDRA (ex: <b>9514</b>, <b>9605</b>, <b>7267</b>), '
        'consulte direto aqui. Útil após navegar no site do SIDRA.</div>',
        unsafe_allow_html=True
    )
    st.markdown("")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        num_tabela = st.text_input("Número da tabela", placeholder="Ex: 9514", key="tab_num")
    with col2:
        num_variavel = st.text_input("Número da variável (deixe em branco para listar todas)", placeholder="Ex: 93", key="var_num")
    with col3:
        periodo_dir = st.text_input("Período (deixe em branco = mais recente)", placeholder="Ex: 2022", key="per_dir")

    if st.button("🔍 Consultar", key="btn_consulta_direta") and num_tabela:
        tabela_id = num_tabela.strip()

        # Mostrar metadados da tabela
        with st.spinner("Buscando metadados da tabela..."):
            meta = buscar_metadados_tabela(tabela_id)

        if meta:
            st.markdown(f"**📊 {meta.get('nome', '')}**")
            st.markdown(f"Pesquisa: {meta.get('pesquisa', {}).get('nome', '')} · ID: `{tabela_id}`")

            # Se não informou variável, listar as disponíveis
            if not num_variavel:
                variaveis = meta.get("variaveis", [])
                if variaveis:
                    st.markdown("**Variáveis disponíveis nesta tabela:**")
                    df_vars = pd.DataFrame([
                        {"ID": v.get("id"), "Nome": v.get("nome"), "Unidade": v.get("unidade","")}
                        for v in variaveis
                    ])
                    st.dataframe(df_vars, use_container_width=True, hide_index=True)
                    st.info("Anote o ID da variável que quer e preencha o campo acima.")
            else:
                # Consultar dado
                per_real = periodo_dir.strip() if periodo_dir.strip() else "last 1"
                with st.spinner(f"Buscando tabela {tabela_id}, variável {num_variavel.strip()}..."):
                    dados, url_usada = consultar_dado(tabela_id, num_variavel.strip(), per_real)

                if dados:
                    for d in dados:
                        val_fmt = formatar_valor(d["valor"], d["unidade"])
                        nome_tab = meta.get("nome", f"Tabela {tabela_id}")
                        st.markdown(f"""
                        <div class="result-box">
                            <div class="result-indicator">Resultado · Casimiro de Abreu · RJ</div>
                            <div class="result-value">{val_fmt}</div>
                            <div class="result-desc">{d['variavel']}</div>
                            <div class="result-meta">
                                📅 <strong>Período:</strong> {d['periodo']}<br>
                                📏 <strong>Unidade:</strong> {d['unidade'] or 'não informada'}<br>
                                📋 <strong>Tabela SIDRA:</strong> {tabela_id} — {nome_tab}<br>
                                🔗 <strong>Fonte:</strong> IBGE — Sistema IBGE de Recuperação Automática (SIDRA)<br>
                                <a href="{url_usada}" target="_blank" style="color:#3fb950">Ver requisição completa ↗</a>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.warning("Dado não encontrado para Casimiro de Abreu com esses parâmetros.")
                    st.code(url_usada)
        else:
            st.error(f"Tabela {tabela_id} não encontrada ou inacessível.")

    # Tabelas úteis conhecidas
    st.markdown("---")
    st.markdown("#### 📌 Tabelas úteis para Casimiro de Abreu")
    tabelas_uteis = {
        "9514": "Censo 2022 — População total",
        "9605": "Censo 2022 — Alfabetização (15+)",
        "9606": "Censo 2022 — Sabe ler e escrever",
        "9872": "Censo 2022 — Frequência escolar por faixa etária",
        "9862": "Censo 2022 — Nível de instrução",
        "9932": "Censo 2022 — Renda domiciliar per capita",
        "9967": "Censo 2022 — Abastecimento de água",
        "7267": "PNAD Contínua — Educação (UF/Brasil)",
    }
    for tid, nome in tabelas_uteis.items():
        col_t, col_b2 = st.columns([5, 1])
        col_t.markdown(f"`{tid}` — {nome}")
        if col_b2.button("Usar", key=f"usar_{tid}"):
            st.session_state["tab_num_prefill"] = tid

# ════════════════════════════════════════════════════════════════
# ABA 3 — Como usar
# ════════════════════════════════════════════════════════════════
with aba3:
    st.markdown("""
### Como funciona

Este app consulta em tempo real a **API pública do IBGE (SIDRA)** e filtra os dados especificamente para o município de **Casimiro de Abreu (cód. 3301306)**.

---

#### 🔎 Aba "Buscar por tema"
1. Digite palavras-chave do dado que você quer (ex: *escola*, *renda*, *criança*)
2. O app lista todas as tabelas do SIDRA que contêm esse termo
3. Escolha a variável e o período que quer
4. Clique em **Buscar dado** → aparece o número com fonte e período

---

#### 📋 Aba "Consultar tabela direta"
1. Se você já sabe o número da tabela (ex: pesquisou no [sidra.ibge.gov.br](https://sidra.ibge.gov.br))
2. Digite o número, a variável e o período
3. O app traz o dado diretamente para Casimiro de Abreu

---

#### ⚠️ Limitação importante
A **PNAD Contínua não desagrega por município** — só UF e regiões.  
Para dados municipais, use tabelas do **Censo Demográfico 2022** ou outras pesquisas que cubram municípios (MUNIC, PAD, etc.).

---

#### 🔗 Links úteis
- [SIDRA — Interface completa](https://sidra.ibge.gov.br)
- [Cidades@ Casimiro de Abreu](https://cidades.ibge.gov.br/brasil/rj/casimiro-de-abreu/panorama)
- [Documentação da API SIDRA](https://servicodados.ibge.gov.br/api/docs/agregados)
""")

# ─── Rodapé ───────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<p style="color:#4d5562;font-size:.75rem;font-family:\'IBM Plex Mono\',monospace;">'
    'Fonte: IBGE — Sistema IBGE de Recuperação Automática (SIDRA) · API pública · '
    f'Última atualização da interface: {datetime.now().strftime("%d/%m/%Y %H:%M")}'
    '</p>',
    unsafe_allow_html=True
)
