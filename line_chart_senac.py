import math
import plotly.graph_objects as go

def gerar_line_chart_senac(resumo_df):
    # Renomear colunas para padronizar
    resumo_df = resumo_df.rename(columns={resumo_df.columns[0]: 'Cargo', resumo_df.columns[1]: 'Quantidade'})
    # ATUAL: quantidade de APRENDIZ
    atual = resumo_df[resumo_df['Cargo'].str.contains('APRENDIZ', case=False, na=False)]['Quantidade'].sum()
    # IDEAL: 5% da soma de todos os cargos exceto os excluídos
    excluidos = ['CONSULTOR', 'MANUTENÇÃO', 'MARKETING', 'GERENTE ADM', 'APRENDIZ']
    mask = ~resumo_df['Cargo'].str.upper().str.contains('|'.join(excluidos), na=False)
    ideal = resumo_df[mask]['Quantidade'].sum() * 0.05
    # Gerar gráfico de linhas
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=['IDEAL', 'ATUAL'],
        y=[ideal, atual],
        mode='lines+markers',
        name='IDEAL vs ATUAL',
        line=dict(color='#7ab3ff', width=3, shape='spline'),
        marker=dict(size=6, line=dict(width=1, color='rgba(0,0,0,0.4)'))
    ))
    # Adicionar annotations para os valores
    # Cor condicional para ATUAL
    atual_color = '#00ff00' if atual >= ideal else 'red'
    fig.add_annotation(x='IDEAL', y=ideal, text=f'{ideal:.1f}', showarrow=False,
                       font=dict(size=14, color='white', weight='bold'), bgcolor='rgba(0,0,0,0.7)',
                       xanchor='left', yanchor='middle', xshift=10)
    fig.add_annotation(x='ATUAL', y=atual, text=f'{atual:.1f}', showarrow=False,
                       font=dict(size=14, color=atual_color, weight='bold'), bgcolor='rgba(0,0,0,0.7)',
                       xanchor='left', yanchor='middle', xshift=10)
    y_max = max(6, math.ceil(max(ideal, atual) + 1))
    dtick = 1 if y_max <= 12 else 2
    fig.update_layout(
        title='SENAC: IDEAL vs ATUAL',
        xaxis_title='',
        yaxis_title='Quantidade',
        yaxis=dict(
            range=[0, y_max],
            dtick=dtick,
            gridcolor='rgba(255,255,255,0.08)',
            zeroline=False
        ),
        xaxis=dict(showgrid=False),
        autosize=True,
        width=389,
        height=216,
        margin=dict(l=15, r=15, t=40, b=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#eaeaea', family='Segoe UI, Arial, sans-serif', size=10),
        legend=dict(orientation='h', x=0, y=-0.2, font=dict(size=9)),
        hovermode='closest'
    )
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'responsive': True, 'displayModeBar': False})
