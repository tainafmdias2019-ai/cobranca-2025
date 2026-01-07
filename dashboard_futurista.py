import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import locale

# Configurar locale para português brasileiro
try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil.1252')
    except:
        pass

# Função para formatar valores em português
def formatar_valor(valor):
    """Formata valor no padrão brasileiro: 1.234.567,89"""
    if pd.isna(valor):
        return "0,00"
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def formatar_int(valor):
    """Formata inteiro no padrão brasileiro: 1.234"""
    if pd.isna(valor):
        return "0"
    return f"{int(valor):,}".replace(",", ".")

# Ler a planilha Excel
arquivo = r"C:\Users\taina.dias\OneDrive - FERREIRA COSTA E CIA LTDA\Área de Trabalho\Fechamento cobrança 25\Fechamento cobrança 25.xlsx"
df = pd.read_excel(arquivo, sheet_name=0)

# Limpar dados
df['Débito 2'] = pd.to_numeric(df['Débito 2'], errors='coerce')
df['Pago 2'] = pd.to_numeric(df['Pago 2'], errors='coerce')
df['Pendente 2'] = pd.to_numeric(df['Pendente 2'], errors='coerce')
df['Débito'] = pd.to_numeric(df['Débito'], errors='coerce')

print("Criando graficos...")

# PALETA DE CORES FUTURISTA
CORES_FUTURISTAS = {
    'roxo_neon': '#9D4EDD',
    'roxo_escuro': '#7209B7',
    'ciano': '#06FFA5',
    'azul_neon': '#00D9FF',
    'rosa_neon': '#FF006E',
    'laranja_neon': '#FF6D00',
    'verde_neon': '#00FF9F',
    'amarelo_neon': '#FFD60A',
    'magenta': '#D946EF',
    'indigo': '#6366F1'
}

# ==============================================================================
# GRÁFICO 1: Barras Empilháveis por Filial (Títulos Pagos vs Em Aberto)
# ==============================================================================
print("1. Grafico de barras empilhaveis por filial...")

filial_status = df.groupby(['Filial', 'Status Débito']).agg({
    'Débito 2': 'sum',
    'Numdoc': 'count'
}).reset_index()

filial_status.columns = ['Filial', 'Status', 'Valor', 'Quantidade']
ordem_filiais = df.groupby('Filial')['Débito 2'].sum().sort_values(ascending=False).index.tolist()

fig1 = go.Figure()

status_cores = {
    'Pago': CORES_FUTURISTAS['verde_neon'],
    'Em aberto': CORES_FUTURISTAS['rosa_neon'],
    'Pendente': CORES_FUTURISTAS['amarelo_neon']
}

for status in sorted(filial_status['Status'].unique()):
    dados_status = filial_status[filial_status['Status'] == status]
    valores = []
    quantidades = []

    for filial in ordem_filiais:
        dados_filial = dados_status[dados_status['Filial'] == filial]
        if len(dados_filial) > 0:
            valores.append(dados_filial['Valor'].values[0])
            quantidades.append(dados_filial['Quantidade'].values[0])
        else:
            valores.append(0)
            quantidades.append(0)

    textos = []
    for i in range(len(ordem_filiais)):
        if quantidades[i] > 0:
            texto = f'Qtd: {formatar_int(quantidades[i])}<br>Valor: R$ {formatar_valor(valores[i])}'
        else:
            texto = ''
        textos.append(texto)

    cor = status_cores.get(status, CORES_FUTURISTAS['magenta'])

    fig1.add_trace(go.Bar(
        name=status,
        x=ordem_filiais,
        y=valores,
        text=textos,
        textposition='inside',
        textfont=dict(color='white', size=10, family='Arial Black'),
        hovertemplate='<b>Filial: %{x}</b><br>Status: ' + status + '<br>%{text}<extra></extra>',
        marker=dict(
            color=cor,
            line=dict(color='rgba(0,0,0,0.3)', width=1)
        )
    ))

fig1.update_layout(
    title={
        'text': '<b>1. Total de Títulos por Filial - Status do Débito</b>',
        'font': {'size': 24, 'color': '#1a1a2e', 'family': 'Arial Black'}
    },
    xaxis_title='Filial',
    yaxis_title='Valor Total (R$)',
    barmode='stack',
    height=600,
    template='plotly_dark',
    font=dict(size=12, family='Arial'),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
        font=dict(size=14, family='Arial Black')
    ),
    paper_bgcolor='rgba(26,26,46,0.9)',
    plot_bgcolor='rgba(26,26,46,0.5)',
    yaxis=dict(
        tickformat=',',
        gridcolor='rgba(255,255,255,0.1)'
    ),
    xaxis=dict(gridcolor='rgba(255,255,255,0.1)')
)

# ==============================================================================
# GRÁFICO 2: Pizza - Total de Débitos por Tipo de Operação
# ==============================================================================
print("2. Grafico pizza por tipo de operacao...")

tipo_operacao = df.groupby('Tipo de Débito').agg({
    'Débito 2': 'sum',
    'Numdoc': 'count'
}).reset_index()

tipo_operacao.columns = ['Tipo', 'Valor', 'Quantidade']
tipo_operacao = tipo_operacao.sort_values('Valor', ascending=False)

cores_pizza2 = [CORES_FUTURISTAS['ciano'], CORES_FUTURISTAS['roxo_neon'], CORES_FUTURISTAS['laranja_neon']]

fig2 = go.Figure(data=[go.Pie(
    labels=tipo_operacao['Tipo'],
    values=tipo_operacao['Valor'],
    texttemplate='<b>%{label}</b><br>%{percent}<br>Qtd: %{customdata[0]}<br>R$ %{customdata[1]}',
    customdata=[[formatar_int(q), formatar_valor(v)] for q, v in zip(tipo_operacao['Quantidade'], tipo_operacao['Valor'])],
    hovertemplate='<b>%{label}</b><br>Quantidade: %{customdata[0]}<br>Valor: R$ %{customdata[1]}<br>Percentual: %{percent}<extra></extra>',
    hole=0.4,
    marker=dict(
        colors=cores_pizza2,
        line=dict(color='#1a1a2e', width=3)
    ),
    textfont=dict(size=14, family='Arial Black', color='white')
)])

fig2.update_layout(
    title={
        'text': '<b>2. Total de Débitos por Tipo de Operação</b>',
        'font': {'size': 24, 'color': '#1a1a2e', 'family': 'Arial Black'}
    },
    height=600,
    template='plotly_dark',
    font=dict(size=12, family='Arial'),
    showlegend=True,
    paper_bgcolor='rgba(26,26,46,0.9)',
    plot_bgcolor='rgba(26,26,46,0.5)',
    legend=dict(font=dict(size=14, family='Arial Black'))
)

# ==============================================================================
# GRÁFICO 3: Pizza - Total de Débitos por Doc Descrição
# ==============================================================================
print("3. Grafico pizza por Doc Descricao...")

doc_descricao = df.groupby('Doc descrição').agg({
    'Débito 2': 'sum',
    'Numdoc': 'count'
}).reset_index()

doc_descricao.columns = ['Descrição', 'Valor', 'Quantidade']
doc_descricao = doc_descricao.sort_values('Valor', ascending=False)

cores_pizza3 = [
    CORES_FUTURISTAS['rosa_neon'],
    CORES_FUTURISTAS['ciano'],
    CORES_FUTURISTAS['amarelo_neon'],
    CORES_FUTURISTAS['roxo_neon'],
    CORES_FUTURISTAS['verde_neon'],
    CORES_FUTURISTAS['azul_neon']
]

fig3 = go.Figure(data=[go.Pie(
    labels=doc_descricao['Descrição'],
    values=doc_descricao['Valor'],
    texttemplate='<b>%{label}</b><br>%{percent}<br>Qtd: %{customdata[0]}<br>R$ %{customdata[1]}',
    customdata=[[formatar_int(q), formatar_valor(v)] for q, v in zip(doc_descricao['Quantidade'], doc_descricao['Valor'])],
    hovertemplate='<b>%{label}</b><br>Quantidade: %{customdata[0]}<br>Valor: R$ %{customdata[1]}<br>Percentual: %{percent}<extra></extra>',
    hole=0.4,
    marker=dict(
        colors=cores_pizza3,
        line=dict(color='#1a1a2e', width=3)
    ),
    textfont=dict(size=12, family='Arial Black', color='white')
)])

fig3.update_layout(
    title={
        'text': '<b>3. Total de Débitos por Doc Descrição</b>',
        'font': {'size': 24, 'color': '#1a1a2e', 'family': 'Arial Black'}
    },
    height=600,
    template='plotly_dark',
    font=dict(size=12, family='Arial'),
    showlegend=True,
    paper_bgcolor='rgba(26,26,46,0.9)',
    plot_bgcolor='rgba(26,26,46,0.5)',
    legend=dict(font=dict(size=14, family='Arial Black'))
)

# ==============================================================================
# GRÁFICO 4: Colunas Empilháveis - Transportadora de Entradas
# ==============================================================================
print("4. Grafico de transportadora de entradas...")

df_entradas = df[df['Tipo de Débito'] == 'ENTRADAS']

if len(df_entradas) > 0:
    transp_entradas = df_entradas.groupby(['Transportadora', 'Doc descrição']).agg({
        'Débito 2': 'sum',
        'Numdoc': 'count'
    }).reset_index()

    transp_entradas.columns = ['Transportadora', 'Tipo', 'Valor', 'Quantidade']
    top_transportadoras = df_entradas.groupby('Transportadora')['Débito 2'].sum().sort_values(ascending=False).head(20).index.tolist()
    transp_entradas_top = transp_entradas[transp_entradas['Transportadora'].isin(top_transportadoras)]

    fig4 = go.Figure()

    cores_tipo = {
        'AVARIA TRANSPORTADOR': CORES_FUTURISTAS['rosa_neon'],
        'TRANSP AVARIA': CORES_FUTURISTAS['ciano'],
        'TRANSP DESISTENCIA': CORES_FUTURISTAS['amarelo_neon'],
        'TRANSP EXTRAVIO': CORES_FUTURISTAS['roxo_neon'],
        'DUPLICATA NOT.FISCAL': CORES_FUTURISTAS['verde_neon'],
        'TITULO NEGOCIADO': CORES_FUTURISTAS['azul_neon']
    }

    for tipo in transp_entradas_top['Tipo'].unique():
        dados_tipo = transp_entradas_top[transp_entradas_top['Tipo'] == tipo]
        valores = []
        quantidades = []

        for transp in top_transportadoras:
            dados_transp = dados_tipo[dados_tipo['Transportadora'] == transp]
            if len(dados_transp) > 0:
                valores.append(dados_transp['Valor'].values[0])
                quantidades.append(dados_transp['Quantidade'].values[0])
            else:
                valores.append(0)
                quantidades.append(0)

        textos = []
        for i in range(len(top_transportadoras)):
            if quantidades[i] > 0:
                texto = f'Qtd: {formatar_int(quantidades[i])}<br>R$ {formatar_valor(valores[i])}'
            else:
                texto = ''
            textos.append(texto)

        cor = cores_tipo.get(tipo, CORES_FUTURISTAS['magenta'])

        fig4.add_trace(go.Bar(
            name=tipo,
            x=top_transportadoras,
            y=valores,
            text=textos,
            textposition='inside',
            textfont=dict(color='white', size=9, family='Arial Black'),
            hovertemplate='<b>%{x}</b><br>Tipo: ' + tipo + '<br>%{text}<extra></extra>',
            marker=dict(
                color=cor,
                line=dict(color='rgba(0,0,0,0.3)', width=1)
            )
        ))

    fig4.update_layout(
        title={
            'text': '<b>4. Total de Débitos por Transportadora de Entradas (Top 20)</b>',
            'font': {'size': 24, 'color': '#1a1a2e', 'family': 'Arial Black'}
        },
        xaxis_title='Transportadora',
        yaxis_title='Valor Total (R$)',
        height=600,
        template='plotly_dark',
        font=dict(size=12, family='Arial'),
        xaxis={'tickangle': -45, 'gridcolor': 'rgba(255,255,255,0.1)'},
        barmode='stack',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=14, family='Arial Black')
        ),
        paper_bgcolor='rgba(26,26,46,0.9)',
        plot_bgcolor='rgba(26,26,46,0.5)',
        yaxis=dict(
            tickformat=',',
            gridcolor='rgba(255,255,255,0.1)'
        )
    )
else:
    fig4 = go.Figure()
    fig4.update_layout(title='<b>4. Nenhum dado de Entradas encontrado</b>')

# ==============================================================================
# GRÁFICO 5: Colunas Empilháveis - Transportadora de Entregas
# ==============================================================================
print("5. Grafico de transportadora de entregas...")

df_entregas = df[df['Tipo de Débito'] == 'ENTREGAS']

if len(df_entregas) > 0:
    transp_entregas = df_entregas.groupby(['Transportadora', 'Doc descrição']).agg({
        'Débito 2': 'sum',
        'Numdoc': 'count'
    }).reset_index()

    transp_entregas.columns = ['Transportadora', 'Tipo', 'Valor', 'Quantidade']
    top_transportadoras_entr = df_entregas.groupby('Transportadora')['Débito 2'].sum().sort_values(ascending=False).head(20).index.tolist()
    transp_entregas_top = transp_entregas[transp_entregas['Transportadora'].isin(top_transportadoras_entr)]

    fig5 = go.Figure()

    cores_tipo = {
        'AVARIA TRANSPORTADOR': CORES_FUTURISTAS['rosa_neon'],
        'TRANSP AVARIA': CORES_FUTURISTAS['ciano'],
        'TRANSP DESISTENCIA': CORES_FUTURISTAS['amarelo_neon'],
        'TRANSP EXTRAVIO': CORES_FUTURISTAS['roxo_neon'],
        'DUPLICATA NOT.FISCAL': CORES_FUTURISTAS['verde_neon'],
        'TITULO NEGOCIADO': CORES_FUTURISTAS['azul_neon']
    }

    for tipo in transp_entregas_top['Tipo'].unique():
        dados_tipo = transp_entregas_top[transp_entregas_top['Tipo'] == tipo]
        valores = []
        quantidades = []

        for transp in top_transportadoras_entr:
            dados_transp = dados_tipo[dados_tipo['Transportadora'] == transp]
            if len(dados_transp) > 0:
                valores.append(dados_transp['Valor'].values[0])
                quantidades.append(dados_transp['Quantidade'].values[0])
            else:
                valores.append(0)
                quantidades.append(0)

        textos = []
        for i in range(len(top_transportadoras_entr)):
            if quantidades[i] > 0:
                texto = f'Qtd: {formatar_int(quantidades[i])}<br>R$ {formatar_valor(valores[i])}'
            else:
                texto = ''
            textos.append(texto)

        cor = cores_tipo.get(tipo, CORES_FUTURISTAS['magenta'])

        fig5.add_trace(go.Bar(
            name=tipo,
            x=top_transportadoras_entr,
            y=valores,
            text=textos,
            textposition='inside',
            textfont=dict(color='white', size=9, family='Arial Black'),
            hovertemplate='<b>%{x}</b><br>Tipo: ' + tipo + '<br>%{text}<extra></extra>',
            marker=dict(
                color=cor,
                line=dict(color='rgba(0,0,0,0.3)', width=1)
            )
        ))

    fig5.update_layout(
        title={
            'text': '<b>5. Total de Débitos por Transportadora de Entregas (Top 20)</b>',
            'font': {'size': 24, 'color': '#1a1a2e', 'family': 'Arial Black'}
        },
        xaxis_title='Transportadora',
        yaxis_title='Valor Total (R$)',
        height=600,
        template='plotly_dark',
        font=dict(size=12, family='Arial'),
        xaxis={'tickangle': -45, 'gridcolor': 'rgba(255,255,255,0.1)'},
        barmode='stack',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=14, family='Arial Black')
        ),
        paper_bgcolor='rgba(26,26,46,0.9)',
        plot_bgcolor='rgba(26,26,46,0.5)',
        yaxis=dict(
            tickformat=',',
            gridcolor='rgba(255,255,255,0.1)'
        )
    )
else:
    fig5 = go.Figure()
    fig5.update_layout(title='<b>5. Nenhum dado de Entregas encontrado</b>')

# ==============================================================================
# GRÁFICO 6: Colunas Empilháveis - Débitos por Mês de Emissão e Tipo de Doc
# ==============================================================================
print("6. Grafico de debitos por mes de emissao e tipo de doc...")

# Filtrar apenas os tipos de doc especificados: AT, TA, TD, TE
tipos_doc_filtrados = ['AT', 'TA', 'TD', 'TE']
df_mes_doc = df[df['Doc'].isin(tipos_doc_filtrados)].copy()

if len(df_mes_doc) > 0:
    # Agrupar por mês de emissão, tipo de doc e status
    mes_doc_status = df_mes_doc.groupby(['Mês Emissão', 'Doc', 'Status Débito']).agg({
        'Débito': 'sum',
        'Numdoc': 'count'
    }).reset_index()

    mes_doc_status.columns = ['Mes', 'TipoDoc', 'Status', 'Valor', 'Quantidade']

    # Ordenar meses cronologicamente
    meses_ordem = sorted(df_mes_doc['Mês Emissão'].unique())

    fig6 = go.Figure()

    # Cores para cada combinação de tipo de doc e status
    cores_doc_status = {
        'AT_EmAberto': CORES_FUTURISTAS['rosa_neon'],
        'AT_Pago': CORES_FUTURISTAS['verde_neon'],
        'TA_EmAberto': CORES_FUTURISTAS['ciano'],
        'TA_Pago': CORES_FUTURISTAS['azul_neon'],
        'TD_EmAberto': CORES_FUTURISTAS['amarelo_neon'],
        'TD_Pago': CORES_FUTURISTAS['laranja_neon'],
        'TE_EmAberto': CORES_FUTURISTAS['roxo_neon'],
        'TE_Pago': CORES_FUTURISTAS['magenta']
    }

    # Para cada tipo de doc
    for tipo_doc in tipos_doc_filtrados:
        # Em Aberto/Pendente (todos os status que não sejam "Pago")
        # Usando: Coluna H (Doc), Coluna S (Status Débito), Coluna X (Débito), Coluna P (Mês Emissão)
        dados_em_aberto = mes_doc_status[
            (mes_doc_status['TipoDoc'] == tipo_doc) &
            (mes_doc_status['Status'] != 'Pago')
        ]

        if len(dados_em_aberto) > 0:
            # Agrupar por mês (somar todos os status não pagos)
            em_aberto_por_mes = dados_em_aberto.groupby('Mes').agg({
                'Valor': 'sum',
                'Quantidade': 'sum'
            }).reset_index()

            valores = []
            quantidades = []

            for mes in meses_ordem:
                dados_mes = em_aberto_por_mes[em_aberto_por_mes['Mes'] == mes]
                if len(dados_mes) > 0:
                    valores.append(dados_mes['Valor'].values[0])
                    quantidades.append(dados_mes['Quantidade'].values[0])
                else:
                    valores.append(0)
                    quantidades.append(0)

            textos = []
            for i in range(len(meses_ordem)):
                if quantidades[i] > 0:
                    texto = f'{tipo_doc} Em Aberto<br>Qtd: {formatar_int(quantidades[i])}<br>R$ {formatar_valor(valores[i])}'
                else:
                    texto = ''
                textos.append(texto)

            cor = cores_doc_status.get(f'{tipo_doc}_EmAberto', CORES_FUTURISTAS['rosa_neon'])

            fig6.add_trace(go.Bar(
                name=f'{tipo_doc} - Em Aberto',
                x=meses_ordem,
                y=valores,
                text=textos,
                textposition='inside',
                textfont=dict(color='white', size=8, family='Arial Black'),
                hovertemplate='<b>%{x}</b><br>%{text}<extra></extra>',
                marker=dict(
                    color=cor,
                    line=dict(color='rgba(0,0,0,0.3)', width=1),
                    pattern=dict(shape="/", bgcolor=cor, fgcolor=f"rgba({int(cor[1:3], 16)}, {int(cor[3:5], 16)}, {int(cor[5:7], 16)}, 0.3)")
                )
            ))

        # Pagos (Status Débito = "Pago")
        # Usando: Coluna H (Doc), Coluna S (Status Débito), Coluna X (Débito), Coluna P (Mês Emissão)
        dados_pagos = mes_doc_status[
            (mes_doc_status['TipoDoc'] == tipo_doc) &
            (mes_doc_status['Status'] == 'Pago')
        ]

        if len(dados_pagos) > 0:
            valores = []
            quantidades = []

            for mes in meses_ordem:
                dados_mes = dados_pagos[dados_pagos['Mes'] == mes]
                if len(dados_mes) > 0:
                    valores.append(dados_mes['Valor'].values[0])
                    quantidades.append(dados_mes['Quantidade'].values[0])
                else:
                    valores.append(0)
                    quantidades.append(0)

            textos = []
            for i in range(len(meses_ordem)):
                if quantidades[i] > 0:
                    texto = f'{tipo_doc} Pago<br>Qtd: {formatar_int(quantidades[i])}<br>R$ {formatar_valor(valores[i])}'
                else:
                    texto = ''
                textos.append(texto)

            cor = cores_doc_status.get(f'{tipo_doc}_Pago', CORES_FUTURISTAS['verde_neon'])

            fig6.add_trace(go.Bar(
                name=f'{tipo_doc} - Pago',
                x=meses_ordem,
                y=valores,
                text=textos,
                textposition='inside',
                textfont=dict(color='white', size=8, family='Arial Black'),
                hovertemplate='<b>%{x}</b><br>%{text}<extra></extra>',
                marker=dict(
                    color=cor,
                    line=dict(color='rgba(0,0,0,0.3)', width=1)
                )
            ))

    fig6.update_layout(
        title={
            'text': '<b>6. Débitos por Mês - Tipo de Doc (AT, TA, TD, TE): Pagos vs Em Aberto</b>',
            'font': {'size': 24, 'color': '#1a1a2e', 'family': 'Arial Black'}
        },
        xaxis_title='Mês de Emissão',
        yaxis_title='Valor Total (R$)',
        height=600,
        template='plotly_dark',
        font=dict(size=12, family='Arial'),
        xaxis={'tickangle': -45, 'gridcolor': 'rgba(255,255,255,0.1)'},
        barmode='stack',
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,
            font=dict(size=12, family='Arial Black')
        ),
        paper_bgcolor='rgba(26,26,46,0.9)',
        plot_bgcolor='rgba(26,26,46,0.5)',
        yaxis=dict(
            tickformat=',',
            gridcolor='rgba(255,255,255,0.1)'
        )
    )
else:
    fig6 = go.Figure()
    fig6.update_layout(title='<b>6. Nenhum dado encontrado para os tipos AT, TA, TD, TE</b>')

# ==============================================================================
# GRÁFICO 7: Pizza - Total PAGO por Tipo de Doc (AT, TA, TE, TD)
# ==============================================================================
print("7. Grafico pizza de total PAGO por tipo de doc...")

# Filtrar apenas os tipos de doc especificados: AT, TA, TE, TD
# E apenas os títulos com Status Débito = "Pago"
tipos_doc_pizza = ['AT', 'TA', 'TE', 'TD']
df_pizza_doc = df[
    (df['Doc'].isin(tipos_doc_pizza)) &
    (df['Status Débito'] == 'Pago')
].copy()

if len(df_pizza_doc) > 0:
    # Agrupar por tipo de doc
    tipo_doc_total = df_pizza_doc.groupby('Doc').agg({
        'Débito': 'sum',
        'Numdoc': 'count'
    }).reset_index()

    tipo_doc_total.columns = ['TipoDoc', 'Valor', 'Quantidade']
    tipo_doc_total = tipo_doc_total.sort_values('Valor', ascending=False)

    # Cores para cada tipo de doc
    cores_pizza_doc = {
        'AT': CORES_FUTURISTAS['rosa_neon'],
        'TA': CORES_FUTURISTAS['ciano'],
        'TD': CORES_FUTURISTAS['amarelo_neon'],
        'TE': CORES_FUTURISTAS['roxo_neon']
    }

    # Ordenar cores de acordo com os dados
    cores_ordenadas = [cores_pizza_doc.get(doc, CORES_FUTURISTAS['magenta']) for doc in tipo_doc_total['TipoDoc']]

    fig7 = go.Figure(data=[go.Pie(
        labels=tipo_doc_total['TipoDoc'],
        values=tipo_doc_total['Valor'],
        texttemplate='<b>%{label}</b><br>%{percent}<br>Qtd: %{customdata[0]}<br>R$ %{customdata[1]}',
        customdata=[[formatar_int(q), formatar_valor(v)] for q, v in zip(tipo_doc_total['Quantidade'], tipo_doc_total['Valor'])],
        hovertemplate='<b>%{label}</b><br>Quantidade: %{customdata[0]}<br>Valor: R$ %{customdata[1]}<br>Percentual: %{percent}<extra></extra>',
        hole=0.4,
        marker=dict(
            colors=cores_ordenadas,
            line=dict(color='#1a1a2e', width=3)
        ),
        textfont=dict(size=16, family='Arial Black', color='white'),
        pull=[0.1 if i == 0 else 0 for i in range(len(tipo_doc_total))]  # Destacar o maior valor
    )])

    fig7.update_layout(
        title={
            'text': '<b>7. Total PAGO por Tipo de Doc (AT, TA, TE, TD)</b>',
            'font': {'size': 24, 'color': '#1a1a2e', 'family': 'Arial Black'}
        },
        height=600,
        template='plotly_dark',
        font=dict(size=12, family='Arial'),
        showlegend=True,
        paper_bgcolor='rgba(26,26,46,0.9)',
        plot_bgcolor='rgba(26,26,46,0.5)',
        legend=dict(
            font=dict(size=14, family='Arial Black'),
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.05
        )
    )

    # Adicionar anotação no centro do donut
    total_geral = tipo_doc_total['Valor'].sum()
    total_qtd = tipo_doc_total['Quantidade'].sum()

    fig7.add_annotation(
        text=f"<b>TOTAL PAGO</b><br>R$ {formatar_valor(total_geral)}<br>{formatar_int(total_qtd)} títulos",
        font=dict(size=16, family='Arial Black', color='#06FFA5'),
        showarrow=False,
        x=0.5,
        y=0.5
    )
else:
    fig7 = go.Figure()
    fig7.update_layout(title='<b>7. Nenhum dado encontrado para os tipos AT, TA, TE, TD</b>')

# ==============================================================================
# CRIAR DASHBOARD HTML COM TODOS OS GRÁFICOS
# ==============================================================================
print("Criando dashboard HTML...")

output_file = r"C:\Users\taina.dias\OneDrive - FERREIRA COSTA E CIA LTDA\Área de Trabalho\Cobrança FC\dashboard.html"

# Calcular totais usando coluna X "Débito" e coluna S "Status Débito"
total_debitos = df['Débito'].sum()

# Filtrar por status e somar os débitos correspondentes
total_pago = df[df['Status Débito'] == 'Pago']['Débito'].sum()

# Somar débitos de status "Em aberto" e outros que não sejam "Pago"
status_pendentes = df[df['Status Débito'] != 'Pago']['Débito'].sum()
total_pendente = status_pendentes

total_titulos = len(df)

# Salvar os gráficos como HTML completo
with open(output_file, 'w', encoding='utf-8') as f:
    f.write('<!DOCTYPE html>\n')
    f.write('<html lang="pt-BR">\n')
    f.write('<head>\n')
    f.write('    <meta charset="UTF-8">\n')
    f.write('    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n')
    f.write('    <title>Dashboard Cobranca 2025 - Ferreira Costa</title>\n')
    f.write('    <link rel="icon" type="image/x-icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>📊</text></svg>">\n')
    f.write('    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Roboto:wght@300;400;700&display=swap" rel="stylesheet">\n')
    f.write('    <style>\n')
    f.write('        * {\n')
    f.write('            margin: 0;\n')
    f.write('            padding: 0;\n')
    f.write('            box-sizing: border-box;\n')
    f.write('        }\n')
    f.write('        body {\n')
    f.write('            font-family: "Roboto", sans-serif;\n')
    f.write('            background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);\n')
    f.write('            min-height: 100vh;\n')
    f.write('            padding: 20px;\n')
    f.write('            position: relative;\n')
    f.write('            overflow-x: hidden;\n')
    f.write('        }\n')
    f.write('        body::before {\n')
    f.write('            content: "";\n')
    f.write('            position: fixed;\n')
    f.write('            top: 0;\n')
    f.write('            left: 0;\n')
    f.write('            width: 100%;\n')
    f.write('            height: 100%;\n')
    f.write('            background: \n')
    f.write('                radial-gradient(circle at 20% 50%, rgba(157, 78, 221, 0.2) 0%, transparent 50%),\n')
    f.write('                radial-gradient(circle at 80% 80%, rgba(6, 255, 165, 0.2) 0%, transparent 50%),\n')
    f.write('                radial-gradient(circle at 40% 20%, rgba(255, 0, 110, 0.2) 0%, transparent 50%);\n')
    f.write('            pointer-events: none;\n')
    f.write('            z-index: 0;\n')
    f.write('        }\n')
    f.write('        .container {\n')
    f.write('            max-width: 1400px;\n')
    f.write('            margin: 0 auto;\n')
    f.write('            position: relative;\n')
    f.write('            z-index: 1;\n')
    f.write('        }\n')
    f.write('        .header {\n')
    f.write('            background: linear-gradient(135deg, rgba(157, 78, 221, 0.3), rgba(6, 255, 165, 0.3));\n')
    f.write('            backdrop-filter: blur(10px);\n')
    f.write('            border: 2px solid rgba(157, 78, 221, 0.5);\n')
    f.write('            border-radius: 20px;\n')
    f.write('            padding: 40px;\n')
    f.write('            margin-bottom: 30px;\n')
    f.write('            box-shadow: 0 20px 60px rgba(157, 78, 221, 0.4), 0 0 40px rgba(6, 255, 165, 0.2);\n')
    f.write('            text-align: center;\n')
    f.write('            position: relative;\n')
    f.write('            overflow: hidden;\n')
    f.write('        }\n')
    f.write('        .header::before {\n')
    f.write('            content: "";\n')
    f.write('            position: absolute;\n')
    f.write('            top: -50%;\n')
    f.write('            left: -50%;\n')
    f.write('            width: 200%;\n')
    f.write('            height: 200%;\n')
    f.write('            background: linear-gradient(45deg, transparent, rgba(157, 78, 221, 0.1), transparent);\n')
    f.write('            animation: rotate 4s linear infinite;\n')
    f.write('        }\n')
    f.write('        @keyframes rotate {\n')
    f.write('            0% { transform: rotate(0deg); }\n')
    f.write('            100% { transform: rotate(360deg); }\n')
    f.write('        }\n')
    f.write('        h1 {\n')
    f.write('            font-family: "Orbitron", sans-serif;\n')
    f.write('            color: #06FFA5;\n')
    f.write('            font-size: 48px;\n')
    f.write('            margin-bottom: 10px;\n')
    f.write('            font-weight: 900;\n')
    f.write('            text-shadow: 0 0 20px rgba(6, 255, 165, 0.8), 0 0 40px rgba(6, 255, 165, 0.5);\n')
    f.write('            position: relative;\n')
    f.write('            z-index: 1;\n')
    f.write('        }\n')
    f.write('        .subtitle {\n')
    f.write('            font-family: "Orbitron", sans-serif;\n')
    f.write('            color: #9D4EDD;\n')
    f.write('            font-size: 20px;\n')
    f.write('            font-weight: 400;\n')
    f.write('            text-shadow: 0 0 10px rgba(157, 78, 221, 0.6);\n')
    f.write('            position: relative;\n')
    f.write('            z-index: 1;\n')
    f.write('        }\n')
    f.write('        .stats {\n')
    f.write('            display: grid;\n')
    f.write('            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));\n')
    f.write('            gap: 20px;\n')
    f.write('            margin-bottom: 30px;\n')
    f.write('        }\n')
    f.write('        .stat-card {\n')
    f.write('            background: linear-gradient(135deg, rgba(157, 78, 221, 0.2), rgba(6, 255, 165, 0.2));\n')
    f.write('            backdrop-filter: blur(10px);\n')
    f.write('            border: 2px solid rgba(157, 78, 221, 0.5);\n')
    f.write('            border-radius: 20px;\n')
    f.write('            padding: 30px;\n')
    f.write('            box-shadow: 0 10px 30px rgba(157, 78, 221, 0.3);\n')
    f.write('            text-align: center;\n')
    f.write('            transition: all 0.3s ease;\n')
    f.write('            position: relative;\n')
    f.write('            overflow: hidden;\n')
    f.write('        }\n')
    f.write('        .stat-card::before {\n')
    f.write('            content: "";\n')
    f.write('            position: absolute;\n')
    f.write('            top: 0;\n')
    f.write('            left: -100%;\n')
    f.write('            width: 100%;\n')
    f.write('            height: 100%;\n')
    f.write('            background: linear-gradient(90deg, transparent, rgba(6, 255, 165, 0.3), transparent);\n')
    f.write('            transition: left 0.5s ease;\n')
    f.write('        }\n')
    f.write('        .stat-card:hover::before {\n')
    f.write('            left: 100%;\n')
    f.write('        }\n')
    f.write('        .stat-card:hover {\n')
    f.write('            transform: translateY(-10px) scale(1.02);\n')
    f.write('            box-shadow: 0 20px 50px rgba(157, 78, 221, 0.5), 0 0 30px rgba(6, 255, 165, 0.3);\n')
    f.write('            border-color: rgba(6, 255, 165, 0.8);\n')
    f.write('        }\n')
    f.write('        .stat-icon {\n')
    f.write('            font-size: 50px;\n')
    f.write('            margin-bottom: 15px;\n')
    f.write('            filter: drop-shadow(0 0 10px rgba(6, 255, 165, 0.6));\n')
    f.write('        }\n')
    f.write('        .stat-value {\n')
    f.write('            font-family: "Orbitron", sans-serif;\n')
    f.write('            font-size: 36px;\n')
    f.write('            font-weight: 700;\n')
    f.write('            color: #06FFA5;\n')
    f.write('            margin-bottom: 10px;\n')
    f.write('            text-shadow: 0 0 15px rgba(6, 255, 165, 0.6);\n')
    f.write('        }\n')
    f.write('        .stat-label {\n')
    f.write('            font-size: 14px;\n')
    f.write('            color: #9D4EDD;\n')
    f.write('            text-transform: uppercase;\n')
    f.write('            letter-spacing: 2px;\n')
    f.write('            font-weight: 700;\n')
    f.write('            text-shadow: 0 0 10px rgba(157, 78, 221, 0.6);\n')
    f.write('        }\n')
    f.write('        .chart-container {\n')
    f.write('            background: linear-gradient(135deg, rgba(26, 26, 46, 0.8), rgba(36, 36, 62, 0.8));\n')
    f.write('            backdrop-filter: blur(10px);\n')
    f.write('            border: 2px solid rgba(157, 78, 221, 0.4);\n')
    f.write('            border-radius: 20px;\n')
    f.write('            padding: 30px;\n')
    f.write('            margin-bottom: 30px;\n')
    f.write('            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5), 0 0 20px rgba(157, 78, 221, 0.2);\n')
    f.write('            transition: all 0.3s ease;\n')
    f.write('        }\n')
    f.write('        .chart-container:hover {\n')
    f.write('            transform: translateY(-5px);\n')
    f.write('            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6), 0 0 40px rgba(157, 78, 221, 0.4);\n')
    f.write('            border-color: rgba(6, 255, 165, 0.6);\n')
    f.write('        }\n')
    f.write('        .footer {\n')
    f.write('            text-align: center;\n')
    f.write('            color: #06FFA5;\n')
    f.write('            padding: 30px;\n')
    f.write('            font-size: 14px;\n')
    f.write('            font-family: "Orbitron", sans-serif;\n')
    f.write('            text-shadow: 0 0 10px rgba(6, 255, 165, 0.6);\n')
    f.write('        }\n')
    f.write('        @media (max-width: 768px) {\n')
    f.write('            h1 {\n')
    f.write('                font-size: 32px;\n')
    f.write('            }\n')
    f.write('            .subtitle {\n')
    f.write('                font-size: 16px;\n')
    f.write('            }\n')
    f.write('            .stat-value {\n')
    f.write('                font-size: 28px;\n')
    f.write('            }\n')
    f.write('        }\n')
    f.write('    </style>\n')
    f.write('</head>\n')
    f.write('<body>\n')
    f.write('    <div class="container">\n')
    f.write('        <div class="header">\n')
    f.write('            <h1>⚡ DASHBOARD COBRANCA 2025 ⚡</h1>\n')
    f.write('            <div class="subtitle">FERREIRA COSTA - ANALISE COMPLETA DE DEBITOS</div>\n')
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="stats">\n')
    f.write(f'            <div class="stat-card">\n')
    f.write(f'                <div class="stat-icon">💰</div>\n')
    f.write(f'                <div class="stat-value">R$ {formatar_valor(total_debitos)}</div>\n')
    f.write(f'                <div class="stat-label">Total de Debitos</div>\n')
    f.write(f'            </div>\n')
    f.write(f'            <div class="stat-card">\n')
    f.write(f'                <div class="stat-icon">✅</div>\n')
    f.write(f'                <div class="stat-value">R$ {formatar_valor(total_pago)}</div>\n')
    f.write(f'                <div class="stat-label">Total Pago</div>\n')
    f.write(f'            </div>\n')
    f.write(f'            <div class="stat-card">\n')
    f.write(f'                <div class="stat-icon">⏳</div>\n')
    f.write(f'                <div class="stat-value">R$ {formatar_valor(total_pendente)}</div>\n')
    f.write(f'                <div class="stat-label">Total Pendente</div>\n')
    f.write(f'            </div>\n')
    f.write(f'            <div class="stat-card">\n')
    f.write(f'                <div class="stat-icon">📄</div>\n')
    f.write(f'                <div class="stat-value">{formatar_int(total_titulos)}</div>\n')
    f.write(f'                <div class="stat-label">Total de Titulos</div>\n')
    f.write(f'            </div>\n')
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="chart-container">\n')
    f.write(fig1.to_html(full_html=False, include_plotlyjs='cdn'))
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="chart-container">\n')
    f.write(fig2.to_html(full_html=False, include_plotlyjs=False))
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="chart-container">\n')
    f.write(fig3.to_html(full_html=False, include_plotlyjs=False))
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="chart-container">\n')
    f.write(fig4.to_html(full_html=False, include_plotlyjs=False))
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="chart-container">\n')
    f.write(fig5.to_html(full_html=False, include_plotlyjs=False))
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="chart-container">\n')
    f.write(fig6.to_html(full_html=False, include_plotlyjs=False))
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="chart-container">\n')
    f.write(fig7.to_html(full_html=False, include_plotlyjs=False))
    f.write('        </div>\n')
    f.write('        \n')
    f.write('        <div class="footer">\n')
    f.write('            <p>Dashboard gerado automaticamente - Ferreira Costa</p>\n')
    f.write('            <p>Data de geracao: ' + pd.Timestamp.now().strftime('%d/%m/%Y %H:%M:%S') + '</p>\n')
    f.write('        </div>\n')
    f.write('    </div>\n')
    f.write('</body>\n')
    f.write('</html>\n')

print("\n" + "="*80)
print("Dashboard criado com sucesso!")
print(f"Arquivo salvo em: {output_file}")
print("="*80)
print("\nResumo dos dados:")
print(f"   Total de registros: {formatar_int(total_titulos)}")
print(f"   Total de debitos: R$ {formatar_valor(total_debitos)}")
print(f"   Total pago: R$ {formatar_valor(total_pago)}")
print(f"   Total pendente: R$ {formatar_valor(total_pendente)}")
print(f"   Numero de filiais: {df['Filial'].nunique()}")
print(f"   Numero de transportadoras: {df['Transportadora'].nunique()}")
print("\nGraficos criados:")
print("   1. Barras empilhaveis por filial (status do debito)")
print("   2. Pizza de debitos por tipo de operacao")
print("   3. Pizza de debitos por Doc Descricao")
print("   4. Colunas empilhaveis por transportadora de ENTRADAS")
print("   5. Colunas empilhaveis por transportadora de ENTREGAS")
print("   6. Colunas empilhaveis por mes - tipo de doc (Pagos vs Em Aberto)")
print("   7. Pizza de total PAGO por tipo de doc (AT, TA, TE, TD)")
print("\n" + "="*80)
