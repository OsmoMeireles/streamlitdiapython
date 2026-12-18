from datetime import date
import io
import os
import textwrap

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

    def gerar_imagem_relatorio(reportes):
        """Gera uma imagem PNG no tamanho mínimo de folha A4 (1240x1754 px - 150 DPI)
        com o logo do Mercado Livre no cabeçalho."""
        largura = 1240
        altura_minima_a4 = 1754
        altura_cabecalho = 150
        margem = 45

        try:
            fonte_titulo = ImageFont.truetype("arialbd.ttf", 34)
            fonte_subtitulo = ImageFont.truetype("arial.ttf", 20)
            fonte_negrito = ImageFont.truetype("arialbd.ttf", 24)
            fonte_texto = ImageFont.truetype("arial.ttf", 22)
        except OSError:
            fonte_titulo = ImageFont.load_default()
            fonte_subtitulo = ImageFont.load_default()
            fonte_negrito = ImageFont.load_default()
            fonte_texto = ImageFont.load_default()

        cartoes_preparados = []
        altura_conteudo = altura_cabecalho + margem

        for item in reportes:
            linhas_texto = textwrap.wrap(item["Passagem de Turno"], width=66)
            if not linhas_texto:
                linhas_texto = ["Sem observações."]

            altura_texto = 90 + (len(linhas_texto) * 30)
            altura_card = max(270, altura_texto + 35)

            cartoes_preparados.append((item, linhas_texto, altura_card))
            altura_conteudo += altura_card + 25

        altura_total = max(altura_minima_a4, altura_conteudo + margem)

        img = Image.new("RGB", (largura, altura_total), color=(248, 249, 250))
        draw = ImageDraw.Draw(img)

        draw.rectangle([(0, 0), (largura, 125)], fill=(255, 230, 0))
        draw.rectangle([(0, 120), (largura, 125)], fill=(30, 58, 138))

        x_titulo = margem
        if os.path.exists(caminho_logo):
            try:
                logo = Image.open(caminho_logo).convert("RGB")
                logo.thumbnail((170, 95))
                y_logo = (120 - logo.height) // 2
                img.paste(logo, (margem, y_logo))
                x_titulo = margem + logo.width + 30
            except Exception:
                pass

        draw.text(
            (x_titulo, 28),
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

        for idx, (item, linhas_texto, altura_card) in enumerate(
            cartoes_preparados, start=1
        ):
            draw.rounded_rectangle(
                [(margem, y_atual), (largura - margem, y_atual + altura_card)],
                radius=12,
                fill=(255, 255, 255),
                outline=(203, 213, 225),
                width=2,
            )

            x_foto = margem + 20
            y_foto = y_atual + 20
            tam_foto = 230

            if item["Imagem"] is not None:
                foto = Image.open(io.BytesIO(item["Imagem"])).convert("RGB")
                foto.thumbnail((tam_foto, tam_foto))
                offset_x = x_foto + (tam_foto - foto.width) // 2
                offset_y = y_foto + (tam_foto - foto.height) // 2
                img.paste(foto, (offset_x, offset_y))
            else:
                draw.rectangle(
                    [(x_foto, y_foto), (x_foto + tam_foto, y_foto + tam_foto)],
                    fill=(241, 245, 249),
                    outline=(203, 213, 225),
                    width=2,
                )
                draw.text(
                    (x_foto + 68, y_foto + 102),
                    "Sem foto",
                    fill=(100, 116, 139),
                    font=fonte_texto,
                )

            x_texto = x_foto + tam_foto + 35
            draw.text(
                (x_texto, y_atual + 24),
                f"#{idx} | Data: {item['Data']} - {item['Turno']} ({item['Tipo de Reporte']})",
                fill=(30, 58, 138),
                font=fonte_negrito,
            )

            draw.line(
                [(x_texto, y_atual + 62), (largura - margem - 25, y_atual + 62)],
                fill=(226, 232, 240),
                width=2,
            )

            y_linha = y_atual + 78
            for linha in linhas_texto:
                draw.text(
                    (x_texto, y_linha),
                    linha,
                    fill=(30, 41, 59),
                    font=fonte_texto,
                )
                y_linha += 30

            y_atual += altura_card + 25

        buffer = io.BytesIO()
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
        imagem_relatorio = gerar_imagem_relatorio(st.session_state.reportes)
        st.download_button(
            label="📥 Baixar Reporte em Imagem A4 (PNG)",
            data=imagem_relatorio,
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

    A4_LARGURA = 2480
    A4_ALTURA = 3508

    CAMINHO_IMG_OOT_REF = "image_09a32b.png"
    CAMINHO_IMG_ROTAS_REF = "image_09a3a6.png"

    def _carregar_fontes_oot_a4():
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
        caminho_b = next((p for p in candidatos_bold if os.path.exists(p)), None)
        caminho_r = next((p for p in candidatos_regular if os.path.exists(p)), None)

        if caminho_b and caminho_r:
            return (
                ImageFont.truetype(caminho_b, 56),  # título
                ImageFont.truetype(caminho_r, 32),  # subtítulo
                ImageFont.truetype(caminho_b, 28),  # KPI título
                ImageFont.truetype(caminho_b, 58),  # KPI valor
                ImageFont.truetype(caminho_b, 32),  # header tabela
                ImageFont.truetype(caminho_r, 32),  # célula tabela
                ImageFont.truetype(caminho_b, 32),  # negrito tabela
            )
        padrao = ImageFont.load_default()
        return (padrao, padrao, padrao, padrao, padrao, padrao, padrao)

    def _encaixar_imagem_na_caixa(img, larg_max, alt_max, fundo=(0, 0, 0)):
        """Redimensiona mantendo proporção e centraliza dentro de uma caixa."""
        caixa = Image.new("RGB", (larg_max, alt_max), color=fundo)
        escala = min(larg_max / max(1, img.width), alt_max / max(1, img.height))
        novo_w = max(1, int(img.width * escala))
        novo_h = max(1, int(img.height * escala))
        img_red = img.resize((novo_w, novo_h), Image.Resampling.LANCZOS)
        ox = (larg_max - novo_w) // 2
        oy = (alt_max - novo_h) // 2
        caixa.paste(img_red, (ox, oy))
        return caixa

    def _desenhar_grafico_oot_pil(df_ondas_plot, largura, altura, fontes):
        """Desenha o gráfico de OOT por Ciclo/Onda com PIL caso Kaleido não esteja disponível."""
        img = Image.new("RGB", (largura, altura), color=(0, 0, 0))
        draw = ImageDraw.Draw(img)
        _, _, _, _, f_hdr, f_cel, f_bold = fontes

        draw.text(
            (36, 24),
            "1. PERFORMANCE OOT (%) POR CICLO/ONDA VS. META (90%)",
            fill=(255, 255, 255),
            font=f_bold,
        )

        x_esq, x_dir = 120, largura - 50
        y_topo, y_base = 105, altura - 150
        alt_area = y_base - y_topo
        larg_area = x_dir - x_esq

        draw.line([(x_esq, y_topo), (x_esq, y_base)], fill=(71, 85, 105), width=3)
        draw.line([(x_esq, y_base), (x_dir, y_base)], fill=(71, 85, 105), width=3)

        y_meta = y_base - int((90.0 / 115.0) * alt_area)
        draw.line([(x_esq, y_meta), (x_dir, y_meta)], fill=(56, 189, 248), width=4)
        draw.text((x_dir - 220, y_meta - 42), "Meta 90%", fill=(56, 189, 248), font=f_hdr)

        n = len(df_ondas_plot)
        if n == 0:
            return img

        passo = larg_area / n
        larg_barra = max(24, int(passo * 0.60))
        ciclos_destaque = {"CICLO CPM", "CICLO PM", "CICLO SDE"}

        for i, (_, row) in enumerate(df_ondas_plot.iterrows()):
            val = float(row["OOT (%)"])
            ciclo = str(row["Ciclo"])
            rotulo = str(row["Ciclo_Onda"])

            cx = int(x_esq + (i + 0.5) * passo)
            x0 = cx - larg_barra // 2
            x1 = cx + larg_barra // 2
            h_barra = int((min(val, 115.0) / 115.0) * alt_area)
            y0 = y_base - h_barra

            cor_barra = (22, 163, 74) if val >= 90.0 else (220, 38, 38)
            draw.rectangle([(x0, y0), (x1, y_base)], fill=cor_barra)
            draw.text((x0 - 8, max(58, y0 - 38)), f"{val:.1f}%", fill=(255, 255, 255), font=f_cel)

            cor_lbl = (255, 226, 0) if ciclo in ciclos_destaque else (226, 232, 240)
            draw.text((x0 - 18, y_base + 16 + (i % 2) * 34), rotulo, fill=cor_lbl, font=f_cel)

        return img

    def _desenhar_grafico_rotas_pil(df_ciclos_plot, medias_map, largura, altura, fontes):
        """Desenha o gráfico de Rotas e Pacotes por Ciclo com PIL caso Kaleido não esteja disponível."""
        img = Image.new("RGB", (largura, altura), color=(0, 0, 0))
        draw = ImageDraw.Draw(img)
        _, _, _, _, f_hdr, f_cel, f_bold = fontes

        draw.text(
            (36, 24),
            "2. QUANTIDADE DE ROTAS E PACOTES POR CICLO",
            fill=(255, 255, 255),
            font=f_bold,
        )

        x_esq, x_dir = 120, largura - 50
        y_topo, y_base = 110, altura - 95
        alt_area = y_base - y_topo
        larg_area = x_dir - x_esq

        draw.line([(x_esq, y_topo), (x_esq, y_base)], fill=(71, 85, 105), width=3)
        draw.line([(x_esq, y_base), (x_dir, y_base)], fill=(71, 85, 105), width=3)

        n = len(df_ciclos_plot)
        if n == 0:
            return img

        max_rotas = max(10.0, float(df_ciclos_plot["Rotas"].max()) * 1.28)
        passo = larg_area / n
        larg_barra = max(60, int(passo * 0.56))

        for i, (_, row) in enumerate(df_ciclos_plot.iterrows()):
            ciclo = str(row["Ciclo"])
            pacotes = int(row["Pacotes"])
            rotas = int(row["Rotas"])

            cx = int(x_esq + (i + 0.5) * passo)
            x0 = cx - larg_barra // 2
            x1 = cx + larg_barra // 2
            h_barra = int((rotas / max_rotas) * alt_area)
            y0 = y_base - h_barra

            draw.rectangle([(x0, y0), (x1, y_base)], fill=(41, 132, 102))

            txt_topo = f"{pacotes:,}".replace(",", ".") + f" pct | {rotas} rotas"
            draw.text((max(24, x0 - 30), max(60, y0 - 40)), txt_topo, fill=(255, 255, 255), font=f_cel)

            if ciclo in medias_map and rotas > 0:
                media_c = float(medias_map[ciclo])
                cor_meta = (22, 163, 74) if media_c >= 90.0 else (220, 38, 38)
                y_mid = (y0 + y_base) // 2 - 18
                draw.text((x0 + 18, y_mid), f"{media_c:.1f}%", fill=cor_meta, font=f_bold)

            draw.text((x0 + 12, y_base + 22), ciclo, fill=(226, 232, 240), font=f_bold)

        return img

    def _obter_imagem_grafico(fig, caminho_ref, largura, altura, fallback_fn):
        if fig is not None:
            try:
                bytes_png = fig.to_image(
                    format="png",
                    width=largura,
                    height=altura,
                    scale=2,
                )
                img_fig = Image.open(io.BytesIO(bytes_png)).convert("RGB")
                return _encaixar_imagem_na_caixa(img_fig, largura, altura, fundo=(0, 0, 0))
            except Exception:
                pass

        if caminho_ref and os.path.exists(caminho_ref):
            try:
                img_ref = Image.open(caminho_ref).convert("RGB")
                return _encaixar_imagem_na_caixa(img_ref, largura, altura, fundo=(0, 0, 0))
            except Exception:
                pass

        return fallback_fn()

    def gerar_reporte_oot_jpg(
        total_pacotes,
        total_rotas,
        media_oot,
        df_ciclos_resumo,
        df_ondas_resumo,
        medias_map,
        fig_oot,
        fig_rotas,
    ):
        """Gera uma imagem JPG em formato A4 (2480x3508) reunindo resumo, tabela e gráficos."""
        margem = 70
        larg_util = A4_LARGURA - 2 * margem
        altura_cabecalho = 210
        altura_resumo = 185

        linhas_tab = len(df_ciclos_resumo) + 1
        altura_linha_tab = 64
        altura_tabela = 76 + linhas_tab * altura_linha_tab

        espaco_secoes = 36
        altura_restante = (
            A4_ALTURA
            - margem * 2
            - altura_cabecalho
            - altura_resumo
            - altura_tabela
            - espaco_secoes * 3
        )
        altura_graf_oot = int(altura_restante * 0.52) if not df_ondas_resumo.empty else 0
        altura_graf_rotas = (
            altura_restante - altura_graf_oot - (espaco_secoes if not df_ondas_resumo.empty else 0)
        )

        fontes_pil = _carregar_fontes_oot_a4()
        fonte_titulo, fonte_sub, fonte_kpi_tit, fonte_kpi_val, fonte_tab_hdr, fonte_tab_cel, fonte_tab_bold = fontes_pil

        canvas = Image.new("RGB", (A4_LARGURA, A4_ALTURA), color=(248, 249, 250))
        draw = ImageDraw.Draw(canvas)

        # 1. Cabeçalho
        y = margem
        draw.rectangle([(margem, y), (A4_LARGURA - margem, y + altura_cabecalho)], fill=(255, 230, 0))
        draw.rectangle(
            [(margem, y + altura_cabecalho - 12), (A4_LARGURA - margem, y + altura_cabecalho)],
            fill=(30, 58, 138),
        )
        draw.text(
            (margem + 40, y + 32),
            "REPORT DE EXPEDIÇÃO DIÁRIO — OOT (SMG1)",
            fill=(15, 23, 42),
            font=fonte_titulo,
        )
        draw.text(
            (margem + 40, y + 116),
            f"Emitido em: {date.today().strftime('%d/%m/%Y')}  |  Meta OOT: 90,0%  |  Folha A4",
            fill=(51, 65, 85),
            font=fonte_sub,
        )

        # 2. Cards de resumo
        y += altura_cabecalho + espaco_secoes
        cards = [
            ("TOTAL DE PACOTES", f"{total_pacotes:,}".replace(",", ".")),
            ("TOTAL DE ROTAS", f"{total_rotas} ROTAS"),
            ("MÉDIA GERAL OOT", f"{media_oot:.1f}%"),
        ]
        espaco_card = 32
        larg_card = (larg_util - 2 * espaco_card) // 3
        for i, (tit, val) in enumerate(cards):
            x0 = margem + i * (larg_card + espaco_card)
            x1 = x0 + larg_card
            draw.rounded_rectangle(
                [(x0, y), (x1, y + altura_resumo)],
                radius=16,
                fill=(255, 255, 255),
                outline=(203, 213, 225),
                width=3,
            )
            draw.text((x0 + 30, y + 24), tit, fill=(100, 116, 139), font=fonte_kpi_tit)
            draw.text((x0 + 30, y + 78), val, fill=(15, 23, 42), font=fonte_kpi_val)

        # 3. Tabela resumo por ciclo
        y += altura_resumo + espaco_secoes
        draw.rounded_rectangle(
            [(margem, y), (A4_LARGURA - margem, y + altura_tabela)],
            radius=16,
            fill=(255, 255, 255),
            outline=(203, 213, 225),
            width=3,
        )
        draw.text((margem + 32, y + 18), "RESUMO POR CICLO", fill=(15, 23, 42), font=fonte_tab_hdr)

        y_tab = y + 66
        col_widths = [
            int(larg_util * 0.28),
            int(larg_util * 0.24),
            int(larg_util * 0.22),
            int(larg_util * 0.26),
        ]
        headers = ["Ciclo", "Pacotes", "Rotas", "Média OOT (Meta 90%)"]

        draw.rectangle([(margem + 20, y_tab), (A4_LARGURA - margem - 20, y_tab + altura_linha_tab)], fill=(15, 23, 42))
        x_cel = margem + 36
        for h_txt, w_col in zip(headers, col_widths):
            draw.text((x_cel, y_tab + 14), h_txt, fill=(255, 255, 255), font=fonte_tab_hdr)
            x_cel += w_col

        for idx_r, row in df_ciclos_resumo.iterrows():
            y_row = y_tab + (idx_r + 1) * altura_linha_tab
            bg_row = (248, 250, 252) if idx_r % 2 == 1 else (255, 255, 255)
            draw.rectangle([(margem + 20, y_row), (A4_LARGURA - margem - 20, y_row + altura_linha_tab)], fill=bg_row)
            draw.line(
                [(margem + 20, y_row + altura_linha_tab), (A4_LARGURA - margem - 20, y_row + altura_linha_tab)],
                fill=(226, 232, 240),
                width=2,
            )

            pct_fmt = f"{int(row['Pacotes']):,}".replace(",", ".")
            rot_fmt = f"{int(row['Rotas'])}"
            oot_val = row["Média OOT"]

            if pd.notna(oot_val):
                oot_fmt = f"{oot_val:.1f}%"
                cor_oot = (22, 163, 74) if oot_val >= 90.0 else (220, 38, 38)
            else:
                oot_fmt = "—"
                cor_oot = (100, 116, 139)

            x_cel = margem + 36
            valores_linha = [
                (str(row["Ciclo"]), fonte_tab_bold, (15, 23, 42)),
                (pct_fmt, fonte_tab_cel, (30, 41, 59)),
                (rot_fmt, fonte_tab_cel, (30, 41, 59)),
                (oot_fmt, fonte_tab_bold, cor_oot),
            ]
            for idx_col, (val_txt, fnt, clr) in enumerate(valores_linha):
                draw.text((x_cel, y_row + 14), val_txt, fill=clr, font=fnt)
                x_cel += col_widths[idx_col]

        # 4. Gráfico 1 (OOT)
        y += altura_tabela + espaco_secoes
        if not df_ondas_resumo.empty:
            img_oot = _obter_imagem_grafico(
                fig_oot,
                CAMINHO_IMG_OOT_REF,
                larg_util,
                altura_graf_oot,
                lambda: _desenhar_grafico_oot_pil(df_ondas_resumo, larg_util, altura_graf_oot, fontes_pil),
            )
            canvas.paste(img_oot, (margem, y))
            y += altura_graf_oot + espaco_secoes

        # 5. Gráfico 2 (Ciclos / Rotas / Pacotes)
        img_rotas = _obter_imagem_grafico(
            fig_rotas,
            CAMINHO_IMG_ROTAS_REF,
            larg_util,
            altura_graf_rotas,
            lambda: _desenhar_grafico_rotas_pil(df_ciclos_resumo, medias_map, larg_util, altura_graf_rotas, fontes_pil),
        )
        canvas.paste(img_rotas, (margem, y))

        buffer = io.BytesIO()
        canvas.save(buffer, format="JPEG", quality=98, subsampling=0, dpi=(300, 300))
        return buffer.getvalue()
