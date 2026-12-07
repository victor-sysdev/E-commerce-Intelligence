
import pandas as pd
import re
from pathlib import Path

# Localização do projeto
BASE_DIR = Path(__file__).resolve().parent

# Procurar a pasta DADOS
DADOS_DIR = BASE_DIR / "DADOS"

print("Diretório do script:", BASE_DIR)
print("Diretório dos dados:", DADOS_DIR)
print("Pasta existe?", DADOS_DIR.exists())

# Importar datasets
df_sp = pd.read_json(DADOS_DIR / "shopee_produtos.json")

df_ml = pd.read_csv(
    DADOS_DIR / "mercado_livre_produtos.xlsx - Produtos.csv"
)

df_az = pd.read_csv(
    DADOS_DIR / "amazon_produtos - amazon_produtos.csv"
)


# ==========================================
# 2. PADRONIZAR NOMES DAS COLUNAS
# ==========================================

df_sp = df_sp.rename(columns={
    'item': 'produto',
    'Produto': 'produto',
    'cat': 'categoria',
    'Categoria': 'categoria',
    'valor': 'preco',
    'Preço': 'preco',
    'Preco': 'preco',
    'nota': 'avaliacao',
    'Avaliação': 'avaliacao',
    'Avaliacao': 'avaliacao',
    'vendas': 'quantidade',
    'Vendas': 'quantidade',
    'dt': 'data',
    'Data': 'data'
})

df_ml = df_ml.rename(columns={
    'nome_produto': 'produto',
    'Produto': 'produto',
    'categoria': 'categoria',
    'Categoria': 'categoria',
    'preco': 'preco',
    'Preço': 'preco',
    'Preco': 'preco',
    'avaliacao': 'avaliacao',
    'Avaliação': 'avaliacao',
    'Avaliacao': 'avaliacao',
    'unidades_vendidas': 'quantidade',
    'Vendas': 'quantidade',
    'data_cadastro': 'data',
    'Data': 'data'
})

df_az = df_az.rename(columns={
    'product_name': 'produto',
    'Produto': 'produto',
    'category': 'categoria',
    'Categoria': 'categoria',
    'price': 'preco',
    'Preço': 'preco',
    'Preco': 'preco',
    'rating': 'avaliacao',
    'Avaliação': 'avaliacao',
    'Avaliacao': 'avaliacao',
    'units_sold': 'quantidade',
    'Vendas': 'quantidade',
    'listing_date': 'data',
    'Data': 'data'
})


# ==========================================
# 3. PADRONIZAR ESTRUTURA DOS DATAFRAMES
# ==========================================

colunas_padrao = [
    'produto',
    'categoria',
    'preco',
    'avaliacao',
    'quantidade',
    'data'
]

def padronizar_dataframe(df):

    # Resolver possíveis colunas duplicadas
    if df.columns.duplicated().any():
        df = df.T.groupby(level=0, sort=False).first().T

    # Manter somente as colunas padronizadas
    df = df.reindex(columns=colunas_padrao)

    return df


df_sp = padronizar_dataframe(df_sp)
df_ml = padronizar_dataframe(df_ml)
df_az = padronizar_dataframe(df_az)


# ==========================================
# 4. COMPARAÇÃO DOS DATAFRAMES
# ==========================================

print("\n========== COMPARAÇÃO DE TABELAS ==========")

print("\nSHOPEE:")
print(df_sp.head())

print("\nMERCADO LIVRE:")
print(df_ml.head())

print("\nAMAZON:")
print(df_az.head())


# ==========================================
# 5. UNIFICAR OS DATAFRAMES
# ==========================================

print("\n========== JUNTANDO TABELAS ==========")

df_vendas = pd.concat(
    [df_sp, df_ml, df_az],
    axis=0,
    ignore_index=True
)

print("Total de registros:", len(df_vendas))


# ==========================================
# 6. LIMPEZA DOS TEXTOS
# ==========================================

# Limpar nomes dos produtos
df_vendas['produto'] = (
    df_vendas['produto']
    .fillna('')
    .astype(str)
    .str.strip()
)

# Limpar categorias
df_vendas['categoria'] = (
    df_vendas['categoria']
    .fillna('')
    .astype(str)
    .str.strip()
)

# Padronizar avaliações como texto
df_vendas['avaliacao'] = (
    df_vendas['avaliacao']
    .astype('string')
    .str.strip()
    .str.replace(',', '.', regex=False)
)


# ==========================================
# 7. TRATAR PREÇOS
# ==========================================

def tratar_preco(valor):

    if pd.isna(valor):
        return float('nan')

    valor = str(valor).strip()

    # Remover símbolo da moeda e espaços
    valor = valor.replace('R$', '')
    valor = valor.replace(' ', '')

    # Remover caracteres não numéricos,
    # preservando pontos, vírgulas e sinais
    valor = re.sub(r'[^0-9,.\-]', '', valor)

    if valor == '':
        return float('nan')

    # Quando existem ponto e vírgula,
    # o último separador é considerado decimal
    if ',' in valor and '.' in valor:

        if valor.rfind(',') > valor.rfind('.'):
            valor = valor.replace('.', '')
            valor = valor.replace(',', '.')

        else:
            valor = valor.replace(',', '')

    # Quando existe somente vírgula
    elif ',' in valor:
        valor = valor.replace(',', '.')

    # Quando existe somente ponto
    elif '.' in valor:

        partes = valor.split('.')

        # Exemplo: 1.500 = 1500
        if len(partes) > 1 and len(partes[-1]) == 3:
            valor = valor.replace('.', '')

    return pd.to_numeric(valor, errors='coerce')


df_vendas['preco'] = df_vendas['preco'].apply(tratar_preco)


# ==========================================
# 8. CONVERTER TIPOS DE DADOS
# ==========================================

# Converter avaliações
df_vendas['avaliacao'] = pd.to_numeric(
    df_vendas['avaliacao'],
    errors='coerce'
)


# Converter quantidade de vendas
def tratar_quantidade(valor):

    if pd.isna(valor):
        return float('nan')

    valor = str(valor).strip()

    valor = re.sub(r'[^0-9,.\-]', '', valor)

    if valor == '':
        return float('nan')

    # Remover separadores de milhar
    # Exemplo: 1.500 ou 1,500 = 1500
    if re.fullmatch(r'-?\d{1,3}([.,]\d{3})+', valor):
        valor = valor.replace('.', '').replace(',', '')

    # Caso contrário, interpretar como número
    else:
        valor = valor.replace(',', '.')

    return pd.to_numeric(valor, errors='coerce')


df_vendas['quantidade'] = df_vendas['quantidade'].apply(
    tratar_quantidade
)


# Converter datas
df_vendas['data'] = pd.to_datetime(
    df_vendas['data'],
    errors='coerce',
    dayfirst=True
)


# ==========================================
# 9. IDENTIFICAR INCONSISTÊNCIAS
# ==========================================

# Produtos sem nome
sem_nome = df_vendas['produto'].eq('')


# Preços inválidos
preco_invalido = (
    df_vendas['preco'].isna() |
    (df_vendas['preco'] <= 0)
)


# Avaliações inválidas
avaliacao_invalida = (
    df_vendas['avaliacao'].isna() |
    (df_vendas['avaliacao'] < 0) |
    (df_vendas['avaliacao'] > 5)
)


# Quantidades inválidas
vendas_invalidas = (
    df_vendas['quantidade'].isna() |
    (df_vendas['quantidade'] < 0) |
    (df_vendas['quantidade'] % 1 != 0)
)


# Produtos duplicados
duplicados = df_vendas.duplicated(keep='first')


# ==========================================
# 10. RELATÓRIO DE INCONSISTÊNCIAS
# ==========================================

print("\n========== RELATÓRIO DE ERROS ==========")

print("Produtos sem nome:", sem_nome.sum())

print("Preços inválidos:", preco_invalido.sum())

print("Avaliações inválidas:", avaliacao_invalida.sum())

print("Vendas inválidas:", vendas_invalidas.sum())

print("Produtos duplicados:", duplicados.sum())


# ==========================================
# 11. SEPARAR REGISTROS VÁLIDOS E REJEITADOS
# ==========================================

# Combinar todas as condições de erro
erros = (
    sem_nome |
    preco_invalido |
    avaliacao_invalida |
    vendas_invalidas |
    duplicados
)


# Criar cópia dos registros rejeitados
rejeitados = df_vendas.loc[erros].copy()


# Criar cópia dos registros válidos
validos = df_vendas.loc[~erros].copy()


# Identificar os motivos de rejeição
def identificar_motivos(indice):

    motivos = []

    if sem_nome.loc[indice]:
        motivos.append('Produto sem nome')

    if preco_invalido.loc[indice]:
        motivos.append('Preço inválido')

    if avaliacao_invalida.loc[indice]:
        motivos.append('Avaliação inválida')

    if vendas_invalidas.loc[indice]:
        motivos.append('Quantidade de vendas inválida')

    if duplicados.loc[indice]:
        motivos.append('Produto duplicado')

    return '; '.join(motivos)


rejeitados['motivo_rejeicao'] = [
    identificar_motivos(indice)
    for indice in rejeitados.index
]


# ==========================================
# 12. RELATÓRIO FINAL
# ==========================================

print("\n========== RESULTADO FINAL ==========")

print("Registros originais:", len(df_vendas))

print("Registros válidos:", len(validos))

print("Registros rejeitados:", len(rejeitados))


print("\nPRODUTOS VÁLIDOS:")
print(validos.head(20))


print("\nPRODUTOS REJEITADOS:")
print(rejeitados.head(20))


# ==========================================
# 13. EXPORTAR ARQUIVOS
# ==========================================

# Consolidar todos os registros
df_consolidado = df_vendas.copy()

df_consolidado['status'] = 'válido'

df_consolidado.loc[erros, 'status'] = 'rejeitado'


# Exportar produtos válidos
validos.to_csv(
    "produtos_validos.csv",
    index=False,
    encoding="utf-8-sig"
)


# Exportar produtos rejeitados
rejeitados.to_csv(
    "produtos_rejeitados.csv",
    index=False,
    encoding="utf-8-sig"
)


# Exportar todos os produtos consolidados
df_consolidado.to_csv(
    "produtos_consolidados.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==========================================
# 14. CONFERÊNCIA DOS RESULTADOS
# ==========================================

print("\n========== PROCESSAMENTO CONCLUÍDO ==========")

print("Arquivos gerados:")

print("1. produtos_validos.csv")
print("2. produtos_rejeitados.csv")
print("3. produtos_consolidados.csv")


print("\n===== DATAFRAME FINAL =====")

print(validos.head())


print("\nINFORMAÇÕES DOS DADOS:")

validos.info()


print("\nVALORES AUSENTES:")

print(validos.isnull().sum())


print("\nQUANTIDADE DE REGISTROS VÁLIDOS:")

print(len(validos))
