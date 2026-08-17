# 🔍 Explorador SIDRA — Casimiro de Abreu

App Python (Streamlit) que consulta qualquer dado disponível no IBGE SIDRA para o município de **Casimiro de Abreu – RJ**.

---

## ▶️ Como rodar na sua máquina

### 1. Instalar Python
Se não tiver instalado: https://python.org/downloads

### 2. Instalar as dependências

Abra o terminal na pasta do projeto e rode:

```bash
pip install -r requirements.txt
```

### 3. Rodar o app

```bash
streamlit run app.py
```

O navegador abre automaticamente em `http://localhost:8501`

---

## 🌐 Como publicar online (grátis) — Streamlit Community Cloud

1. Suba este projeto para um repositório GitHub
2. Acesse https://share.streamlit.io
3. Faça login com GitHub
4. Clique em **New app** → selecione o repositório → `app.py`
5. Clique **Deploy** — fica online em ~2 minutos

---

## 🔎 O que você pode buscar

Digite qualquer palavra no campo de busca:

| Você digita | Exemplos de dados que aparecem |
|---|---|
| `escola` | Frequência escolar por faixa etária, matrículas |
| `criança` | Crianças 0-3, 4-5 anos na escola |
| `analfabetismo` | Taxa de analfabetismo 15+ |
| `renda` | Rendimento domiciliar per capita |
| `trabalho` | Emprego, desemprego, informalidade |
| `saneamento` | Água, esgoto, lixo |
| `domicílio` | Tipo, condição de ocupação |
| `raça` | Distribuição por cor/raça |
| `instrução` | Nível de instrução da população |

---

## ⚠️ Nota sobre a PNAD Contínua

A PNAD **não tem dados municipais** — só estaduais e regionais.  
Para Casimiro de Abreu, os dados municipais vêm principalmente do **Censo Demográfico 2022**.

---

## 📋 Código do município
`3301306` — fixo no app, todos os resultados são filtrados para este município.
