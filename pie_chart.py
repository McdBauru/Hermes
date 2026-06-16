import plotly.graph_objects as go

def gerar_pie_chart(categorias, total_funcionarios, em_admissao_loja):
    labels = list(categorias.keys()) + ['EM ADMISSÃO']
    values = list(categorias.values()) + [em_admissao_loja]
    colors = ['#7ab3ff', '#82e3c6', '#f4c87a', '#d69cff', '#ff8a65']
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        textinfo='label+percent',
        textposition='outside',
        automargin=True,
        hovertemplate='%{label}: %{value}<extra></extra>',
        textfont=dict(color='#eaeaea', size=10),
        domain=dict(x=[0.25, 1.0], y=[0.0, 1.0]),
        marker=dict(
            colors=colors,
            line=dict(color='rgba(0,0,0,0.6)', width=2)
        )
    )])
    fig.update_layout(
        title=dict(
            text=f'TOTAL {total_funcionarios + em_admissao_loja}<br>EM ADMISSÃO: {em_admissao_loja}',
            x=0.0,
            xanchor='left',
            y=0.98,
            yanchor='top',
            pad=dict(t=12)
        ),
        autosize=True,
        width=389,
        height=216,
        margin=dict(l=60, r=15, t=70, b=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#eaeaea', family='"Segoe UI", Arial, sans-serif', size=11),
        legend=dict(orientation='h', x=0, y=-0.2, font=dict(color='#cfcfcf', size=10)),
        showlegend=False,
        hovermode='closest'
    )
    return fig.to_html(full_html=False, include_plotlyjs=False, config={'responsive': True, 'displayModeBar': False})