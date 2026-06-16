# -*- coding: utf-8 -*-


"""
MELHORIAS FUTURAS (anotadas para atualizações):

1. Segurança de Dados:
   - Mover caminhos hardcoded (ORFEUS_PATH, TOTAL_PATH) para variáveis de ambiente ou arquivo config.json.
   - Evitar exposição de caminhos sensíveis no código.

2. Tratamento de Erros:
   - Adicionar logs mais específicos em blocos try/except (ex.: detalhes de falhas de leitura de Excel).
   - Melhorar mensagens de erro para debug.

3. Performance:
   - Otimizar leituras de Excel com usecols mais restritivo e lazy loading para grandes datasets.
   - Cache de dados processados para evitar reprocessamento desnecessário.

4. Git Commits:
   - Tornar mensagens de commit mais descritivas (ex.: incluir loja ou data específica).
   - Adicionar opção para commits condicionais (só se houver mudanças significativas).

5. Testes:
   - Adicionar testes unitários para funções como agregar_categorias(), calcular_em_admissao().
   - Usar pytest ou unittest para validação de dados.

6. Configuração:
   - Mover constantes (LOJAS, caminhos, headers) para config.json ou .env.
   - Suporte a configuração dinâmica via argumentos de linha de comando.

7. Logs:
   - Expandir auto_git_push.log com mais detalhes (tempo de execução, erros específicos).
   - Rotação de logs para evitar arquivos muito grandes.

8. UI/UX:
   - Adicionar filtros/busca nas tabelas.
   - Exportar dados para CSV/PDF diretamente da página.
   - Responsividade aprimorada para mobile.

9. Dependências:
   - Criar requirements.txt com versões fixas.
   - Verificar compatibilidade com Python 3.8+.

10. Automação:
    - Adicionar notificações (email/Slack) em caso de falhas.
    - Suporte a múltiplos repositórios Git.

Essas melhorias são opcionais e podem ser implementadas conforme necessidade de escalabilidade.
"""

import pandas as pd
import os
import re
from pathlib import Path
from pie_chart import gerar_pie_chart
import json
import argparse

def parse_date(cell):
    if pd.isna(cell) or cell == '':
        return pd.NaT
    cell_str = str(cell).strip()
    # Try to find date pattern dd/mm/yy or dd/mm/yyyy
    match = re.match(r'(\d{1,2}/\d{1,2}/\d{2,4})', cell_str)
    if match:
        date_str = match.group(1)
        return pd.to_datetime(date_str, errors='coerce')
    else:
        return pd.to_datetime(cell_str, errors='coerce')


# Função geral para formatar valores em HTML colorido
import unicodedata
def valor_para_html(cell):
    # Normaliza para remover acentos e padronizar
    def normalize(s):
        return unicodedata.normalize('NFKD', str(s)).encode('ASCII', 'ignore').decode('ASCII').strip().upper()
    
    cell_str = normalize(cell)
    
    # N/A values should be visible; render them as blue text so the user can
    # distinguish them.  (if for some reason you prefer a checkmark instead,
    # change this block accordingly)
    if cell_str in ['N/A', 'NA', 'N A', 'N-A', 'N/A.', 'N/A-', 'N/A/', 'N/A ', 'NA ', 'N A ']:
        return '<span style="color: #0074d9; font-weight: bold; font-size: 1.1em;">N/A</span>'
    
    # Verde para certo
    if cell_str in ['1', '1.0', 'SIM', 'YES', 'TRUE', 'V', '✔', 'CERTO']:
        return '<span style="color: green; font-weight: bold; font-size: 1.1em;">✔</span>'
    
    # Vermelho para X explícito
    if cell_str == 'X':
        return '<span style="color: red; font-weight: bold; font-size: 1.1em;">X</span>'
    
    # Vazio, falso ou 0: X vermelho
    if pd.isna(cell) or cell_str in ['', '0', '0.0', 'NAO', 'NO', 'FALSE', '✗', 'ERRADO', 'FALSO']:
        return '<span style="color: red; font-weight: bold; font-size: 1.1em;">X</span>'
    
    # Valor padrão
    return f'<span style="color: #555;">{cell}</span>'

# Mantém a função formatar_checkbox para uso futuro, se necessário
def formatar_checkbox(cell, col_idx, colunas):
    colunas_checkbox = list(range(5, 12))  # Índices 5-11
    if col_idx not in colunas_checkbox:
        return None
    return valor_para_html(cell)

# Configuração dos arquivos
# Usar Path para lidar com caracteres especiais corretamente

# Primeiro, verificar se há arquivo local na pasta do projeto
arquivo_local = Path('.') / 'ORFEUS 8.1.2 - CALCULO DE CONTRATAÇÃO 2026.xlsm'

if arquivo_local.exists():
    print(f"[DEBUG] Usando arquivo local: {arquivo_local}")
    ORFEUS_PATH = str(arquivo_local)
else:
    # Buscar no OneDrive
    base_docs = Path.home() / "OneDrive" / "Documentos" / "MARCELO" / "CONTRATAÇÃO"

    # Buscar diretório °TABELAS
    tabelas_dirs = list(base_docs.glob("*TABELAS*"))
    print(f"[DEBUG] Diretórios encontrados: {[d.name for d in tabelas_dirs]}")

    if tabelas_dirs:
        TABELAS_DIR = tabelas_dirs[0]
        print(f"[DEBUG] Usando diretório: {TABELAS_DIR}")
        
        # Buscar arquivos
        orfeus_files = list(TABELAS_DIR.glob("*ORFEUS*.xlsm"))
        # Filtrar arquivos que não são temporários (~$)
        orfeus_files = [f for f in orfeus_files if not f.name.startswith('~$')]
        # Ordenar por nome para pegar o mais recente (8.1.2 antes de Beta)
        orfeus_files.sort(key=lambda x: x.name, reverse=True)
        ORFEUS_PATH = str(orfeus_files[0]) if orfeus_files else None
        print(f"[DEBUG] ORFEUS_PATH: {ORFEUS_PATH}")
    else:
        ORFEUS_PATH = None

# TOTAL_PATH sempre do OneDrive (pode ajustar se necessário)
base_docs = Path.home() / "OneDrive" / "Documentos" / "MARCELO" / "CONTRATAÇÃO"
tabelas_dirs = list(base_docs.glob("*TABELAS*"))
if tabelas_dirs:
    TABELAS_DIR = tabelas_dirs[0]
    total_files = list(TABELAS_DIR.glob("*CALCULO?SENAC*/*MENORES*.xlsm"))
    if not total_files:
        senac_dir = list(TABELAS_DIR.glob("*SENAC*"))
        if senac_dir:
            total_files = list(senac_dir[0].glob("*.xlsm"))
    TOTAL_PATH = str(total_files[0]) if total_files else None
    print(f"[DEBUG] TOTAL_PATH: {TOTAL_PATH}")
else:
    print("[ERRO] Não foi possível encontrar o diretório °TABELAS")
    ORFEUS_PATH = None
    TOTAL_PATH = None

# Configuração das lojas e arquivos
LOJAS = [
    ("BAS", ORFEUS_PATH),
    ("BSN", ORFEUS_PATH),
    ("BAU", ORFEUS_PATH),
    ("BAD", ORFEUS_PATH),
    ("BDO", ORFEUS_PATH),
    ("BAC", ORFEUS_PATH),
    ("LPT", ORFEUS_PATH)
]
# Função para agregar categorias
def agregar_categorias(resumo_df):
    # Renomear colunas para padronizar
    resumo_df = resumo_df.rename(columns={resumo_df.columns[0]: 'Cargo', resumo_df.columns[1]: 'Quantidade'})
    
    # Filtrar sequencialmente para evitar sobreposição
    aprendizes = resumo_df[resumo_df['Cargo'].str.contains('APRENDIZ', case=False, na=False)]
    restantes_apos_aprendizes = resumo_df[~resumo_df['Cargo'].str.contains('APRENDIZ', case=False, na=False)]
    
    atendentes = restantes_apos_aprendizes[restantes_apos_aprendizes['Cargo'].str.contains('ATENDENTE', case=False, na=False)]
    restantes_apos_atendentes = restantes_apos_aprendizes[~restantes_apos_aprendizes['Cargo'].str.contains('ATENDENTE', case=False, na=False)]
    
    treinadores = restantes_apos_atendentes[restantes_apos_atendentes['Cargo'].str.contains('TREINADOR', case=False, na=False)]
    restantes_apos_treinadores = restantes_apos_atendentes[~restantes_apos_atendentes['Cargo'].str.contains('TREINADOR', case=False, na=False)]
    
    embaixadores = restantes_apos_treinadores[restantes_apos_treinadores['Cargo'].str.contains('EMBAIXADOR', case=False, na=False)]
    
    categorias = {
        'ATENDENTES': atendentes['Quantidade'].sum(),
        'APRENDIZES': aprendizes['Quantidade'].sum(),
        'TREINADORES': treinadores['Quantidade'].sum(),
        'EMBAIXADORES': embaixadores['Quantidade'].sum(),
    }
    return categorias

# Função para calcular EM ADMISSÃO
def calcular_em_admissao():
    em_admissao = {}
    if not TOTAL_PATH or not os.path.exists(TOTAL_PATH):
        print("[ERRO] TOTAL_PATH nao encontrado. EM ADMISSAO sera zero.")
        return {loja: 0 for loja, _ in LOJAS}
    # Ler a data de referência de TOTAL_PATH "Funcionários" célula C2 (linha 2, coluna C)
    df_func_full = pd.read_excel(TOTAL_PATH, sheet_name="Funcionários", header=None)
    data_ref = pd.to_datetime(df_func_full.iloc[1, 2], errors='coerce')  # linha 2 (0-indexed 1), coluna 2 (C)
    for loja, arquivo in LOJAS:
        # Ler admissões da loja
        df_adm = carregar_tabela(loja, arquivo)
        if df_adm is not None and not df_adm.empty:
            # INICIO está no índice 1 (coluna C, a segunda coluna após NOME)
            df_adm['INICIO'] = df_adm.iloc[:, 1].apply(parse_date)
            count = df_adm[df_adm['INICIO'] > data_ref].shape[0]
            em_admissao[loja] = count
        else:
            em_admissao[loja] = 0
    return em_admissao

HEADER_ROW = 8  # linha 9 (header=8)
USECOLS = "A:S"  # colunas A a S (A será removida após leitura)

# Verificar abas disponíveis
try:
    with pd.ExcelFile(TOTAL_PATH) as xls:
        print("Abas disponíveis em TOTAL_PATH:", xls.sheet_names)
except Exception as e:
    print(f"Erro ao abrir TOTAL_PATH: {e}")


def carregar_tabela(sheet_name, arquivo):
    try:
        if not arquivo or not os.path.exists(arquivo):
            print(f"  [ERRO] Arquivo nao encontrado: {arquivo}")
            return None
        print(f"  [DEBUG] Lendo aba '{sheet_name}' do arquivo...")
        # read without treating any strings as NaN so that literal "N/A" values
        # are preserved (otherwise pandas converts them to NaN and we display a red X)
        df = pd.read_excel(
            arquivo,
            sheet_name=sheet_name,
            header=HEADER_ROW,
            usecols=USECOLS,
            nrows=500,
            na_filter=False,          # do not detect missing values
            dtype=str                 # read everything as string for consistent formatting
        )
        print(f"  [DEBUG] Lidas {len(df)} linhas, {df.shape[1]} colunas")
        
        # Remover coluna Unnamed: 0 se existir (coluna A vazia)
        if 'Unnamed: 0' in df.columns:
            df = df.drop(columns=['Unnamed: 0'])
            print(f"  [DEBUG] Removida coluna Unnamed: 0")
        
        df = df.dropna(how="all").reset_index(drop=True)
        print(f"  [DEBUG] Após dropna: {len(df)} linhas")
        print(f"  [DEBUG] Colunas: {list(df.columns)}")
        
        # Filtrar linhas onde INICIO é vazio ou >= hoje
        # INICIO está no índice 1 (coluna C, agora que removemos a coluna A)
        if not df.empty and df.shape[1] > 1:
            print(f"  [DEBUG] Filtrando por data INICIO...")
            df['INICIO_temp'] = df.iloc[:, 1].apply(parse_date)
            today = pd.to_datetime('today').normalize()
            df = df[(df['INICIO_temp'].isna()) | (df['INICIO_temp'] >= today)]
            df = df.drop(columns=['INICIO_temp'])
            print(f"  [DEBUG] Após filtro de data: {len(df)} linhas")
        return df
    except Exception as e:
        print(f"  [ERRO] Carregar tabela '{sheet_name}': {str(e)}")
        return None


# Função para carregar o resumo de cada loja a partir do TOTAL_PATH
def carregar_resumo(sheet_name, arquivo=TOTAL_PATH):
    try:
        if not arquivo or not os.path.exists(arquivo):
            print(f"Erro ao carregar resumo para {sheet_name}: arquivo nao encontrado: {arquivo}")
            return None
        # Lê apenas as colunas A e B, a partir da linha 2 (header=1)
        df = pd.read_excel(arquivo, sheet_name=sheet_name, header=1, usecols="A:B")
        df = df.dropna(how="all").reset_index(drop=True)
        # Remover linhas onde a coluna 'Cargo' contém 'TOTAL' (ignorando maiúsculas/minúsculas)
        if not df.empty:
            df = df[~df.iloc[:, 0].str.contains('TOTAL', case=False, na=False)]
        print(f"Resumo para {sheet_name}: {df.shape} linhas, colunas: {list(df.columns)}")
        print(df.head())
        return df
    except Exception as e:
        print(f"Erro ao carregar resumo para {sheet_name}: {e}")
        return None


# Função para carregar menores de cada loja a partir da aba MENORES
def carregar_menores(arquivo=TOTAL_PATH):
    try:
        if not arquivo or not os.path.exists(arquivo):
            print(f"Erro ao carregar menores: arquivo nao encontrado: {arquivo}")
            return None
        # Lê a aba MENORES, assumindo header na linha 0 ou 1, ajustar conforme necessário
        df = pd.read_excel(arquivo, sheet_name="MENORES", header=0)  # Ajustar header se necessário
        df = df.dropna(how="all").reset_index(drop=True)
        print(f"Menores: {df.shape} linhas, colunas: {list(df.columns)}")
        print(df.head())
        return df
    except Exception as e:
        print(f"Erro ao carregar menores: {e}")
        return None



def gerar_html(saida_html="index.html"):
    abas_html = ""
    conteudos_html = ""
    first = True
    loja_classes = {
        'BAS': 'tabela-bas',
        'BSN': 'tabela-bsn',
        'BAU': 'tabela-bau',
        'BAD': 'tabela-bad',
        'BDO': 'tabela-bdo',
        'BAC': 'tabela-bac',
        'LPT': 'tabela-lpt',
    }
    # Mapeamento de razões sociais para siglas
    mapeamento_menores = {
        'BAU WEST SIDE COM DE ALIM LTDA': 'BAU',
        'Q.S.C. COMERCIO DE ALIMENTOS LTDA': 'BAC',
        'LPT COMERCIO DE ALIMENTOS LTDA': 'LPT',
        'LEGIAO MIRIM DE LENCOIS PAULISTA': 'LPT',
        'BSN COMERCIO DE ALIMENTOS LTDA': 'BSN',
        'BDO COMERCIO DE ALIMENTOS LTDA': 'BDO',
        'BAS COMERCIO DE ALIMENTOS LTDA': 'BAS',
        'BAD COMERCIO DE ALIMENTOS LTDA': 'BAD'
    }
    # Carregar dados de menores
    menores_df = carregar_menores()
    menores_por_loja = {}
    if menores_df is not None:
        for _, row in menores_df.iterrows():
            razao_social = row.iloc[0]  # Assumindo coluna 0 é razão social
            quantidade = row.iloc[1] if len(row) > 1 else 0  # Assumindo coluna 1 é quantidade
            sigla = mapeamento_menores.get(razao_social.strip(), None)
            if sigla:
                menores_por_loja[sigla] = menores_por_loja.get(sigla, 0) + quantidade
    # Calcular EM ADMISSÃO
    em_admissao = calcular_em_admissao()
    for loja, arquivo in LOJAS:
        print(f"\n\n{'='*60}")
        print(f"Processando loja: {loja}")
        print(f"{'='*60}")
        tabela_html = ""
        resumo_html = ""
        bloco_html = ""
        if not arquivo or not os.path.exists(arquivo):
            print(f"  [ERRO] Arquivo não encontrado: {arquivo}")
            tabela_html = f'<div class="erro">Arquivo {arquivo} não encontrado.</div>'
            bloco_html = tabela_html
        else:
            print(f"  Carregando tabela...")
            df = carregar_tabela(loja, arquivo)
            if df is None:
                print(f"  [ERRO] Falha ao carregar tabela")
                tabela_html = f'<div class="erro">Erro ao ler a aba {loja} do arquivo {arquivo}.</div>'
                bloco_html = tabela_html
            else:
                print(f"  Gerando HTML da tabela...")
                colunas = [str(col) for col in df.columns]
                linhas = df.fillna("").values.tolist()

                def formatar_data(cell):
                    import re
                    from datetime import datetime
                    import pandas as pd
                    if cell is None or (isinstance(cell, float) and pd.isna(cell)):
                        return ""
                    if isinstance(cell, str):
                        m = re.match(r"(\d{4})-(\d{2})-(\d{2})(?:[ T].*)?", cell)
                        if m:
                            return f"{m.group(3)}/{m.group(2)}/{m.group(1)}"
                    if isinstance(cell, (datetime, pd.Timestamp)):
                        if pd.isna(cell):
                            return ""
                        return cell.strftime("%d/%m/%Y")
                    return cell

                # CALCADO está no índice 17 (coluna R, após remover coluna A)
                # Agora a busca é dinamicamente feita com a função abaixo
                calcado_idx = None
                for idx, col in enumerate(colunas):
                    if str(col).strip().lower().replace('ç','c') == 'calcado':
                        calcado_idx = idx
                        print(f"  [DEBUG] CALCADO encontrado no índice {idx}")
                        break


                def formatar_celula(cell, idx):
                    # Aplica valor_para_html em qualquer coluna que represente campos de
                    # tipo "checkbox" (RG, Conta, CTPS, etc.).
                    # Anteriormente usávamos índices fixos 5..11, o que deixava de fora
                    # a nova coluna "Conta".  Agora detectamos pelos nomes das colunas.
                    nome = colunas[idx].strip().upper()
                    campos_checkbox = {
                        'RG',
                        'CONTA',
                        'CTPS',
                        'COMPROVANTE DE ENDEREÇO',
                        'VT',
                        'PIS',
                        'DOC. RESPONSÁVEL',
                        'DOC. DEPENDENTE'
                    }
                    if nome in campos_checkbox:
                        return valor_para_html(cell)
                    # Para as demais colunas, mostrar valor normal ou formatar como data
                    return formatar_data(cell)

                table_class = loja_classes.get(loja, 'tabela-loja') + ' tabela-nova'
                
                tabela_html = f'<div class="tabela-wrapper"><table class="{table_class}">' \
                    + '<thead><tr>' + ''.join(f'<th>{col}</th>' for col in colunas) + '</tr></thead>' \
                    + '<tbody>' + ''.join('<tr>' + ''.join(f'<td>{formatar_celula(cell, idx)}</td>' for idx, cell in enumerate(row)) + '</tr>' for row in linhas) + '</tbody>' \
                    + '</table></div>'

                # Exibir a tabela de TOTAL_PATH (apenas colunas A e B) ao lado da principal
                print(f"  Carregando resumo...")
                try:
                    resumo_df = carregar_resumo(loja)
                    print(f"  [DEBUG] Resumo carregado com {len(resumo_df) if resumo_df is not None else 0} linhas")
                    if resumo_df is not None and not resumo_df.empty:
                        resumo_df = resumo_df.iloc[:, :2]
                        # Renomear colunas para padronizar
                        resumo_df = resumo_df.rename(columns={resumo_df.columns[0]: 'Cargo', resumo_df.columns[1]: 'Quantidade'})
                        colunas_resumo = ["Cargo", "Quantidade"]
                        resumo_html += f'<div class="tabela-container"><table class="tabela-nova tabela-resumo {loja_classes.get(loja, "tabela-loja")}">'
                        resumo_html += '<thead><tr>' + ''.join(f'<th>{col}</th>' for col in colunas_resumo) + '</tr></thead>'
                        resumo_html += '<tbody>'
                        for row in resumo_df.itertuples(index=False):
                            cells = list(row)[:2]
                            resumo_html += '<tr>' + ''.join(f'<td>{"" if pd.isna(c) else c}</td>' for c in cells) + '</tr>'
                        # Adicionar linha EM ADMISSÃO
                        resumo_html += f'<tr><td>EM ADMISSÃO</td><td>{em_admissao.get(loja, 0)}</td></tr>'
                        resumo_html += '</tbody></table></div>'

                        # Adicionar bloco de menores
                        quantidade_menores = menores_por_loja.get(loja, 0)
                        resumo_html += f'<div class="bloco-menores {loja_classes.get(loja, "tabela-loja")}"><h4>Quantidade de Menores: {quantidade_menores}</h4></div>'

                        # Adicionar gráficos lado a lado
                        print(f"  Gerando gráficos...")
                        resumo_html += '<div class="pie-and-senac">'
                        try:
                            categorias = agregar_categorias(resumo_df.copy())
                            # Somar apenas os 4 tipos do gráfico
                            total_funcionarios = sum(categorias.values())
                            print(f"  Gerando pie chart...")
                            pie_chart_html = gerar_pie_chart(categorias, total_funcionarios, em_admissao.get(loja, 0))
                            resumo_html += f'<div class="pie-chart-container">{pie_chart_html}</div>'

                            # Adicionar gráfico de linhas SENAC IDEAL vs ATUAL
                            print(f"  Gerando line chart...")
                            try:
                                from line_chart_senac import gerar_line_chart_senac
                                line_chart_html = gerar_line_chart_senac(resumo_df.copy())
                                resumo_html += f'<div class="line-chart-container">{line_chart_html}</div>'
                            except Exception as e:
                                print(f"  [ERRO] Gráfico de linhas: {str(e)}")
                                resumo_html += f'<div class="erro">Erro ao gerar gráfico de linhas: {str(e)}</div>'
                            print(f"  Gráficos gerados com sucesso")
                        except Exception as e:
                            print(f"  [ERRO] Gráficos: {str(e)}")
                            resumo_html += f'<div class="erro">Erro ao gerar gráficos: {str(e)}</div>'
                        resumo_html += '</div>'
                    elif resumo_df is not None and resumo_df.empty:
                        resumo_html = '<div class="blocos-resumo"><div class="bloco-resumo">Sem dados de resumo.</div></div>'
                    else:
                        resumo_html = ''
                except Exception as e:
                    resumo_html = f'<div class="erro">Erro ao ler resumo: {str(e)}</div>'
                # Layout: título acima, tabela e gráfico lado a lado
                bloco_html = (
                    '<div class="layout-tabela-blocos">'
                    '<h3 class="chart-title">DADOS DE ADMISSÃO</h3>'
                    f'{tabela_html}'
                    '<h3 class="chart-title">TOTAL DE FUNCIONÁRIOS</h3>'
                    '<div class="total-section">'
                    f'{resumo_html}'
                    '</div></div>'
                )

        print(f"  Finalizando loja {loja}...\n")
        abas_html += f'<button class="tab-button{' active' if first else ''}" onclick="showTab(\'{loja}\')">{loja}</button>'
        conteudos_html += f'<div class="tab-content{' active' if first else ''}" id="tab-{loja}" style="display:{' block' if first else 'none'}"><div class="chart-container"><h2 class="chart-title">{loja}</h2>{bloco_html}</div></div>'
        first = False
    
    print(f"\n\nGerando arquivo HTML final...")

    html = f"""
<!DOCTYPE html>
<html lang=\"pt-BR\">
    <!-- ...restante do HTML... -->
    <head>
        <meta charset=\"UTF-8\">
        <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0, viewport-fit=cover, maximum-scale=5.0, user-scalable=yes\">
        <meta name=\"theme-color\" content=\"#004687\">
        <meta name=\"apple-mobile-web-app-capable\" content=\"yes\">
        <meta name=\"apple-mobile-web-app-status-bar-style\" content=\"black-translucent\">
        <meta name=\"apple-mobile-web-app-title\" content=\"Resumo de Funcionários\">
        <meta name=\"description\" content=\"Resumo de dados de funcionários com tabelas e gráficos\">
        <title>Resumo de Funcionários</title>
        <link rel=\"stylesheet\" href=\"css/index.css\">
        <script charset="utf-8" src="https://cdn.plot.ly/plotly-3.3.1.min.js" integrity="sha256-4rD3fugVb/nVJYUv5Ky3v+fYXoouHaBSP20WIJuEiWg=" crossorigin="anonymous"></script>
    </head>
    <body>
        <div class=\"main-wrapper\">
            <h1 id=\"main-title\">Resumo de Funcionários</h1>
            <div class=\"tabs-container\">{abas_html}</div>
            <div class=\"conteudos\">{conteudos_html}</div>
        </div>
        <script>
        function showTab(loja) {{
            var tabs = document.querySelectorAll('.tab-content');
            var buttons = document.querySelectorAll('.tab-button');
            tabs.forEach(function(tab) {{ tab.style.display = 'none'; tab.classList.remove('active'); }});
            buttons.forEach(function(btn) {{ btn.classList.remove('active'); }});
            document.getElementById('tab-' + loja).style.display = 'block';
            document.getElementById('tab-' + loja).classList.add('active');
            var btn = Array.from(buttons).find(b => b.textContent === loja);
            if (btn) btn.classList.add('active');
            // Reset scroll to start
            var tabsContainer = document.querySelector('.tabs-container');
            if (tabsContainer) tabsContainer.scrollLeft = 0;
        }}
        </script>
    </body>
</html>
    """

    with open(saida_html, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Arquivo HTML gerado com sucesso: {saida_html}")


if __name__ == "__main__":
    import sys
    # Forçar UTF-8 para output
    if sys.stdout.encoding != 'utf-8':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    # Argumentos de linha de comando
    parser = argparse.ArgumentParser(description="Gerador de site com tabelas e gráficos.")
    parser.add_argument("--config", type=str, default="config.json", help="Caminho para o arquivo de configuração.")
    parser.add_argument("--saida", type=str, default="index.html", help="Caminho para o arquivo HTML de saída.")
    args = parser.parse_args()

    print("\n" + "="*80)
    print("INICIANDO GERACAO DE SITE")
    print("="*80 + "\n")
    try:
        gerar_html(saida_html=args.saida)
        print("\n" + "="*80)
        print("[OK] PROCESSO CONCLUIDO COM SUCESSO")
        print("="*80)
    except Exception as e:
        print(f"\n[ERRO FATAL]: {str(e)}")
        import traceback
        traceback.print_exc()