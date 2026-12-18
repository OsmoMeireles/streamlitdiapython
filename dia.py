from datetime import date
import io
import os

import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Reporte SMG1", page_icon="📄", layout="wide")

# --- Menu Lateral (Botões para mudar de página) ---
with st.sidebar:
    st.markdown("### Navegação")
    col_btn1, col_btn2 = st.columns(2)

    if "pagina_atual" not in st.session_state:
        st.session_state.pagina_atual = "Reporte"

    with col_btn1:
        if st.button("📝 Reporte", use_container_width=True):
            st.session_state.pagina_atual = "Reporte"
    with col_btn2:
        if st.button("📊 OOT", use_container_width=True):
            st.session_state.pagina_atual = "OOT"

    st.divider()
    st.caption(f"Página ativa: **{st.session_state.pagina_atual}**")


# ==============================================================================
# PÁGINA 1: REPORTE
# ==============================================================================
if st.session_state.pagina_atual == "Reporte":
    caminho_logo = "mercado livre.jfif"

    if os.path.exists(caminho_logo):
        st.image(caminho_logo, width=200)

    st.title("📄 Reporte SMG1")

    if "reportes" not in st.session_state:
        st.session_state.reportes = []

    def _carregar_fontes_reporte():
        candidatos_bold = [
            "arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        ]
        candidatos_regular = [
            "arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]

        fonte_b = next((p for p in candidatos_bold if os.path.exists(p)), None)
        fonte_r = next(
            (p for p in candidatos_regular if os.path.exists(p)), None
        )

        if fonte_b and fonte_r:
            return (
                ImageFont.truetype(fonte_b, 34),
                ImageFont.truetype(fonte_r, 21),
                ImageFont.truetype(fonte_b, 24),
                ImageFont.truetype(fonte_r, 23),
            )
        padrao = ImageFont.load_default()
        return (padrao, padrao, padrao, padrao)

    def _quebrar_texto_por_largura(draw, texto, fonte, largura_max):
        """Quebra o texto considerando parágrafos e largura real em pixels."""
        linhas_finais = []
        for paragrafo in texto.splitlines() or [""]:
            palavras = paragrafo.split()
            if not palavras:
                linhas_finais.append("")
                continue

            linha_atual = palavras[0]
            for palavra in palavras[1:]:
                teste = f"{linha_atual} {palavra}"
                bbox = draw.textbbox((0, 0), teste, font=fonte)
                if (bbox[2] - bbox[0]) <= largura_max:
                    linha_atual = teste
                else:
                    linhas_finais.append(linha_atual)
                    linha_atual = palavra
            linhas_finais.append(linha_atual)

        return linhas_finais or ["Sem observações."]

    def gerar_imagem_relatorio(reportes, formato="PNG"):
        """Gera imagem em PNG ou JPG de alta nitidez, ajustando a altura ao conteúdo."""
        largura = 1400
        altura_minima = 1754 if formato.upper() == "PNG" else 600
        altura_cabecalho = 150
        margem = 45
        larg_card = largura - 2 * margem

        fonte_titulo, fonte_subtitulo, fonte_negrito, fonte_texto = (
            _carregar_fontes_reporte()
        )

        img_med = Image.new("RGB", (largura, 200), color=(255, 255, 255))
        draw_med = ImageDraw.Draw(img_med)

        tam_foto_base = 260
        larg_area_texto = larg_card - (20 + tam_foto_base + 35 + 25)
        altura_linha = 32

        cartoes_preparados = []
        altura_conteudo = altura_cabecalho + margem

        for item in reportes:
            linhas_texto = _quebrar_texto_por_largura(
                draw_med,
                item["Passagem de Turno"],
                fonte_texto,
                larg_area_texto,
            )

            altura_foto_real = tam_foto_base
            foto_redimensionada = None
            if item["Imagem"] is not None:
                try:
                    foto_orig = Image.open(
                        io.BytesIO(item["Imagem"])
                    ).convert("RGB")
                    escala_w = tam_foto_base / max(1, foto_orig.width)
                    novo_w = max(1, int(foto_orig.width * escala_w))
                    novo_h = max(1, int(foto_orig.height * escala_w))
                    if novo_h > 420:
                        escala_h = 420 / novo_h
                        novo_w = max(1, int(novo_w * escala_h))
                        novo_h = max(1, int(novo_h * escala_h))
                    foto_redimensionada = foto_orig.resize(
                        (novo_w, novo_h), Image.Resampling.LANCZOS
                    )
                    altura_foto_real = max(200, novo_h)
                except Exception:
                    foto_redimensionada = None

            altura_bloco_texto = 85 + len(linhas_texto) * altura_linha
            altura_card = max(
                250, altura_foto_real + 40, altura_bloco_texto + 30
            )

            cartoes_preparados.append((
                item,
                linhas_texto,
                foto_redimensionada,
                altura_foto_real,
                altura_card,
            ))
            altura_conteudo += altura_card + 25

        altura_total = max(altura_minima, altura_conteudo + margem)

        img = Image.new("RGB", (largura, altura_total), color=(248, 249, 250))
        draw = ImageDraw.Draw(img)

        draw.rectangle([(0, 0), (largura, 125)], fill=(255, 230, 0))
        draw.rectangle([(0, 120), (largura, 125)], fill=(30, 58, 138))

        x_titulo = margem
        if os.path.exists(caminho_logo):
            try:
                logo = Image.open(caminho_logo).convert("RGB")
                logo.thumbnail((180, 96), Image.Resampling.LANCZOS)
                y_logo = (120 - logo.height) // 2
                img.paste(logo, (margem, y_logo))
                x_titulo = margem + logo.width + 30
            except Exception:
                pass

        draw.text(
            (x_titulo, 26),
            "REPORTE DE MONITORAMENTO - SMG1",
            fill=(15, 23, 42),
            font=fonte_titulo,
        )
        draw.text(
            (x_titulo, 74),
            f"Total de registros: {len(reportes)}  |  Emitido em: {date.today().strftime('%d/%m/%Y')}",
            fill=(51, 65, 85),
            font=fonte_subtitulo,
        )

        y_atual = altura_cabecalho

        for idx, (
            item,
            linhas_texto,
            foto_redimensionada,
            altura_foto_real,
            altura_card,
        ) in enumerate(cartoes_preparados, start=1):
            draw.rounded_rectangle(
                [(margem, y_atual), (largura - margem, y_atual + altura_card)],
                radius=12,
                fill=(255, 255, 255),
                outline=(203, 213, 225),
                width=2,
            )

            x_foto = margem + 20
            y_foto = y_atual + 20

            if foto_redimensionada is not None:
                offset_x = (
                    x_foto + (tam_foto_base - foto_redimensionada.width) // 2
                )
                offset_y = (
                    y_foto + (altura_foto_real - foto_redimensionada.height) // 2
                )
                img.paste(foto_redimensionada, (offset_x, offset_y))
            else:
                draw.rectangle(
                    [
                        (x_foto, y_foto),
                        (x_foto + tam_foto_base, y_foto + 220),
                    ],
                    fill=(241, 245, 249),
                    outline=(203, 213, 225),
                    width=2,
                )
                draw.text(
                    (x_foto + 85, y_foto + 98),
                    "Sem foto",
                    fill=(100, 116, 139),
                    font=fonte_texto,
                )

            x_texto = x_foto + tam_foto_base + 35
            draw.text(
                (x_texto, y_atual + 22),
                f"#{idx} | Data: {item['Data']} - {item['Turno']} ({item['Tipo de Reporte']})",
                fill=(30, 58, 138),
                font=fonte_negrito,
            )

            draw.line(
                [(x_texto, y_atual + 60), (largura - margem - 25, y_atual + 60)],
                fill=(226, 232, 240),
                width=2,
            )

            y_linha = y_atual + 76
            for linha in linhas_texto:
                draw.text(
                    (x_texto, y_linha),
                    linha,
                    fill=(30, 41, 59),
                    font=fonte_texto,
                )
                y_linha += altura_linha

            y_atual += altura_card + 25

        buffer = io.BytesIO()
        if formato.upper() == "JPG" or formato.upper() == "JPEG":
            img.save(buffer, format="JPEG", quality=98, subsampling=0)
        else:
            img.save(buffer, format="PNG", dpi=(150, 150))
        return buffer.getvalue()

    with st.form("form_reporte", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            data_reporte = st.date_input(
                "Data do Reporte *",
                value=date.today(),
                format="DD/MM/YYYY",
            )
            tipo_reporte = st.selectbox(
                "Tipo de Reporte *",
                [
                    "Comunicação de Acidentes",
                    "Passagem de Turno",
                    "OOT",
                    "Outros",
                ],
            )
        with col2:
            turno = st.selectbox(
                "Turno *",
                ["1º Turno (Manhã)", "2º Turno (Tarde)", "3º Turno (Noite)"],
            )

        passagem_turno = st.text_area(
            "Reporte Detalhado *",
            placeholder="Descreva as ocorrências, status da operação e pendências para o próximo turno...",
            height=140,
        )

        imagem = st.file_uploader(
            "Evidência / Imagem (opcional)",
            type=["png", "jpg", "jpeg", "webp", "jfif"],
        )

        salvar = st.form_submit_button("Registrar Reporte")

    if salvar:
        if passagem_turno.strip():
            dados_imagem = imagem.getvalue() if imagem is not None else None

            st.session_state.reportes.append({
                "Data": data_reporte.strftime("%d/%m/%Y"),
                "Turno": turno,
                "Tipo de Reporte": tipo_reporte,
                "Passagem de Turno": passagem_turno.strip(),
                "Imagem": dados_imagem,
            })
            st.success("Reporte registrado com sucesso!")
        else:
            st.warning(
                "Preencha o campo de Passagem de Turno antes de registrar."
            )

    st.divider()
    st.subheader(f"Reportes Registrados ({len(st.session_state.reportes)})")

    if st.session_state.reportes:
        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            imagem_relatorio_jpg = gerar_imagem_relatorio(
                st.session_state.reportes, formato="JPG"
            )
            st.download_button(
                label="📥 Baixar Reporte em JPG (Alta Nitidez)",
                data=imagem_relatorio_jpg,
                file_name=f"reporte_smg1_{date.today().strftime('%d_%m_%Y')}.jpg",
                mime="image/jpeg",
                use_container_width=True,
            )
        with col_dl2:
            imagem_relatorio_png = gerar_imagem_relatorio(
                st.session_state.reportes, formato="PNG"
            )
            st.download_button(
                label="📥 Baixar Reporte em PNG A4",
                data=imagem_relatorio_png,
                file_name=f"reporte_smg1_{date.today().strftime('%d_%m_%Y')}.png",
                mime="image/png",
                use_container_width=True,
            )

        dados_tabela = [
            {k: v for k, v in item.items() if k != "Imagem"}
            for item in st.session_state.reportes
        ]
        st.dataframe(dados_tabela, use_container_width=True)

        st.write("### Detalhes e Evidências")
        for idx, item in enumerate(st.session_state.reportes, start=1):
            col1, col2 = st.columns([1, 3])
            with col1:
                if item["Imagem"] is not None:
                    st.image(item["Imagem"], use_container_width=True)
                else:
                    st.info("Sem imagem anexada")
            with col2:
                st.write(
                    f"**#{idx} — {item['Data']} | {item['Turno']} ({item['Tipo de Reporte']})**"
                )
                st.write(item["Passagem de Turno"])
            st.divider()
    else:
        st.info("Nenhum reporte registrado ainda.")


# ==============================================================================
# PÁGINA 2: OOT (Report de Expedição Diário)
# ==============================================================================
elif st.session_state.pagina_atual == "OOT":
    st.title("📊 Report de Expedição Diário — OOT")
    st.caption("Meta OOT = 90% | Resultados ≥ 90% em Verde e < 90% em Vermelho")

    if "oot_dados" not in st.session_state:
        st.session_state.oot_dados = {
            "CICLO CPM": {
                "Pacotes": 10898,
                "Rotas": 52,
                "Ondas": {"1ª onda": 96.2, "2ª onda": 96.2},
            },
            "CICLO AM": {
                "Pacotes": 17584,
                "Rotas": 100,
                "Ondas": {
                    "1ª onda": 92.3,
                    "2ª onda": 92.3,
                    "3ª onda": 92.3,
                    "4ª onda": 92.3,
                    "5ª onda": 84.6,
                    "6ª onda": 71.4,
                },
            },
            "CICLO PM": {
                "Pacotes": 13523,
                "Rotas": 146,
                "Ondas": {
                    "1ª onda": 97.2,
                    "2ª onda": 68.4,
                    "3ª onda": 91.7,
                    "4ª onda": 100.0,
                },
            },
            "CICLO SD": {
                "Pacotes": 1346,
                "Rotas": 33,
                "Ondas": {"1ª onda": 97.0},
            },
            "CICLO EXTRA": {
                "Pacotes": 0,
                "Rotas": 0,
                "Ondas": {},
            },
            "CICLO SDE": {
                "Pacotes": 243,
                "Rotas": 13,
                "Ondas": {"1ª onda": 92.3},
            },
        }

    with st.expander("📝 Preencher / Alterar Dados por Ciclo e Onda", expanded=True):
        for ciclo, info in st.session_state.oot_dados.items():
            st.markdown(f"### {ciclo}")
            c_pac, c_rot = st.columns(2)

            with c_pac:
                info["Pacotes"] = st.number_input(
                    "Pacotes",
                    min_value=0,
                    value=int(info["Pacotes"]),
                    step=1,
                    key=f"pac_{ciclo}",
                )
            with c_rot:
                info["Rotas"] = st.number_input(
                    "Rotas",
                    min_value=0,
                    value=int(info["Rotas"]),
                    step=1,
                    key=f"rot_{ciclo}",
                )

            st.markdown("**Performance OOT:**")
            ondas_dict = info["Ondas"]
            if ondas_dict:
                cols_ondas = st.columns(min(4, len(ondas_dict)))
                for idx_onda, (nome_onda, valor_oot) in enumerate(ondas_dict.items()):
                    with cols_ondas[idx_onda % len(cols_ondas)]:
                        ondas_dict[nome_onda] = st.number_input(
                            f"{nome_onda}:",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(valor_oot),
                            step=0.1,
                            format="%.1f",
                            key=f"oot_{ciclo}_{nome_onda}",
                        )
            else:
                st.caption("Nenhuma onda configurada neste ciclo.")

            c_add, c_rem = st.columns(2)
            with c_add:
                if st.button(f"➕ Adicionar onda em {ciclo}", key=f"add_{ciclo}"):
                    prox_num = len(ondas_dict) + 1
                    novo_nome = f"{prox_num}ª onda"
                    while novo_nome in ondas_dict:
                        prox_num += 1
                        novo_nome = f"{prox_num}ª onda"
                    ondas_dict[novo_nome] = 90.0
                    st.rerun()

            with c_rem:
                if ondas_dict and st.button(
                    f"➖ Remover última onda de {ciclo}", key=f"rem_{ciclo}"
                ):
                    ultima_chave = list(ondas_dict.keys())[-1]
                    del ondas_dict[ultima_chave]
                    st.rerun()

            st.divider()

    linhas_ciclos = []
    linhas_ondas = []

    for ciclo, info in st.session_state.oot_dados.items():
        linhas_ciclos.append({
            "Ciclo": ciclo,
            "Pacotes": info["Pacotes"],
            "Rotas": info["Rotas"],
        })
        for nome_onda, valor_oot in info["Ondas"].items():
            linhas_ondas.append({
                "Ciclo": ciclo,
                "Onda": nome_onda.upper(),
                "OOT (%)": valor_oot,
            })

    df_ciclos = pd.DataFrame(linhas_ciclos)
    df_ondas = pd.DataFrame(linhas_ondas)

    medias_por_ciclo = (
        df_ondas.groupby("Ciclo")["OOT (%)"].mean().to_dict()
        if not df_ondas.empty
        else {}
    )
    df_ciclos["Média OOT"] = df_ciclos["Ciclo"].map(medias_por_ciclo)

    total_pacotes = int(df_ciclos["Pacotes"].sum())
    total_rotas = int(df_ciclos["Rotas"].sum())
    media_oot = float(df_ondas["OOT (%)"].mean()) if not df_ondas.empty else 0.0

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric(
        "📦 Total de Pacotes (Todos os Ciclos)",
        f"{total_pacotes:,}".replace(",", "."),
    )
    col_m2.metric("🚚 Total de Rotas (Todos os Ciclos)", f"{total_rotas} ROTAS")
    col_m3.metric(
        "🎯 Média Geral OOT",
        f"{media_oot:.1f}%",
        delta=f"{media_oot - 90:.1f}% vs Meta",
    )

    st.divider()

    # --- Gráfico 1: Performance OOT (%) por Onda (tamanho reduzido pela metade) ---
    st.subheader("1. Performance OOT (%) por Ciclo/Onda vs. Meta (90%)")

    fig_oot = None
    if not df_ondas.empty:
        df_ondas["Ciclo_Onda"] = (
            df_ondas["Ciclo"].str.replace("CICLO ", "", regex=False)
            + " - "
            + df_ondas["Onda"]
        )

        ciclos_destaque = {"CICLO CPM", "CICLO PM", "CICLO SDE"}
        labels_eixo_x = [
            f"<span style='color:#FFE200; font-weight:bold;'>{texto}</span>"
            if ciclo in ciclos_destaque
            else texto
            for ciclo, texto in zip(df_ondas["Ciclo"], df_ondas["Ciclo_Onda"])
        ]

        cores_barras = [
            "#16a34a" if val >= 90.0 else "#dc2626" for val in df_ondas["OOT (%)"]
        ]

        fig_oot = go.Figure()

        fig_oot.add_trace(
            go.Bar(
                x=df_ondas["Ciclo_Onda"],
                y=df_ondas["OOT (%)"],
                marker_color=cores_barras,
                text=[f"{val:.1f}%" for val in df_ondas["OOT (%)"]],
                textposition="outside",
                textfont=dict(size=11, color="white"),
                name="Performance OOT (%)",
            )
        )

        fig_oot.add_trace(
            go.Scatter(
                x=df_ondas["Ciclo_Onda"],
                y=[90.0] * len(df_ondas),
                mode="lines",
                line=dict(color="#38bdf8", width=2, dash="dash"),
                name="Meta OOT (90%)",
            )
        )

        fig_oot.update_layout(
            paper_bgcolor="black",
            plot_bgcolor="black",
            font=dict(color="white", size=10),
            yaxis=dict(title="Performance (%)", range=[0, 118], gridcolor="#1e293b"),
            xaxis=dict(
                title="Ciclo / Onda",
                tickmode="array",
                tickvals=df_ondas["Ciclo_Onda"],
                ticktext=labels_eixo_x,
                tickangle=-25,
                tickfont=dict(size=9),
            ),
            barmode="group",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                font=dict(size=10),
            ),
            margin=dict(b=60, t=40, l=45, r=25),
            height=240,
        )

        _, col_g1, _ = st.columns([1, 2, 1])
        with col_g1:
            st.plotly_chart(fig_oot, use_container_width=True, config={"toImageButtonOptions": {"scale": 2}})
    else:
        df_ondas["Ciclo_Onda"] = []
        st.info("Adicione pelo menos uma onda para exibir o gráfico de OOT.")

    st.divider()

    # --- Gráfico 2: Quantidade de Rotas e Pacotes por Ciclo (tamanho reduzido pela metade) ---
    st.subheader("2. Quantidade de Rotas e Pacotes por Ciclo")

    limite_y_rotas = max(10, float(df_ciclos["Rotas"].max()) * 1.28)

    textos_ciclos = [
        f"{int(p):,}".replace(",", ".") + f" pct | {int(r)} rotas"
        for p, r in zip(df_ciclos["Pacotes"], df_ciclos["Rotas"])
    ]

    anotacoes_meta_ciclo = []
    status_meta_texto = []

    for ciclo, rotas in zip(df_ciclos["Ciclo"], df_ciclos["Rotas"]):
        if ciclo in medias_por_ciclo:
            media_c = medias_por_ciclo[ciclo]
            bateu_meta = media_c >= 90.0
            rotulo_meta = f"{media_c:.1f}%"
            cor_meta = "#16a34a" if bateu_meta else "#dc2626"
        else:
            rotulo_meta = "—"
            cor_meta = "#cbd5e1"

        status_meta_texto.append(rotulo_meta)

        if rotas > 0:
            anotacoes_meta_ciclo.append(
                dict(
                    x=ciclo,
                    y=rotas / 2,
                    text=f"<b>{rotulo_meta}</b>",
                    showarrow=False,
                    font=dict(color=cor_meta, size=10),
                    bgcolor="rgba(15, 23, 42, 0.85)",
                    borderpad=2,
                    xref="x",
                    yref="y",
                )
            )

    fig_rotas = go.Figure(
        data=[
            go.Bar(
                x=df_ciclos["Ciclo"],
                y=df_ciclos["Rotas"],
                customdata=list(zip(df_ciclos["Pacotes"], status_meta_texto)),
                marker_color="#298466",
                text=textos_ciclos,
                textposition="outside",
                textfont=dict(size=11, color="white"),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Rotas: %{y}<br>"
                    "Pacotes: %{customdata[0]:,}<br>"
                    "Média OOT: %{customdata[1]}<extra></extra>"
                ),
                name="Rotas",
            )
        ]
    )

    fig_rotas.update_layout(
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white", size=11),
        yaxis=dict(
            title="Quantidade de Rotas",
            range=[0, limite_y_rotas],
            gridcolor="#1e293b",
        ),
        xaxis=dict(title="Ciclo", tickfont=dict(size=10)),
        annotations=anotacoes_meta_ciclo,
        margin=dict(b=40, t=30, l=45, r=25),
        height=220,
    )

    _, col_g2, _ = st.columns([1, 2, 1])
    with col_g2:
        st.plotly_chart(fig_rotas, use_container_width=True, config={"toImageButtonOptions": {"scale": 2}})
