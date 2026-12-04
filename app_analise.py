
import pandas as pd

df_sp = pd.read_json("DADOS/shopee_produtos.json")

df_ml = pd.read_csv("DADOS/mercado_livre_produtos.xlsx - Produtos.csv")

df_az = pd.read_csv("DADOS/amazon_produtos - amazon_produtos.csv")


df_sp = df_sp.rename(columns={
    'item': 'produto',
    'Produto': 'produto',
    'cat': 'Categoria',
    'valor': 'Preco',
    'Preço': 'Preco',
    'nota': 'Avaliacao',
    'Avaliação': 'Avaliacao',
    'vendas': 'Vendas',
    'dt': 'Data'
})

df_ml = df_ml.rename(columns={
    'nome_produto': 'produto',
    'Produto': 'produto',
    'categoria': 'Categoria',
    'preco': 'Preco',
    'Preço': 'Preco',
    'avaliacao': 'Avaliacao',
    'Avaliação': 'Avaliacao',
    'unidades_vendidas': 'Vendas',
    'data_cadastro': 'Data'
})

df_az = df_az.rename(columns={
    'product_name': 'produto',
    'Produto': 'produto',
    'category': 'Categoria',
    'price': 'Preco',
    'Preço': 'Preco',
    'rating': 'Avaliacao',
    'Avaliação': 'Avaliacao',
    'units_sold': 'Vendas',
    'listing_date': 'Data'
})



colunas_padrao = [
    'produto',
    'Categoria',
    'Preco',
    'Avaliacao',
    'Vendas',
    'Data'
]

df_sp = df_sp.reindex(columns=colunas_padrao)
df_ml = df_ml.reindex(columns=colunas_padrao)
df_az = df_az.reindex(columns=colunas_padrao)


print("\n========== COMPARAÇÃO DE TABELAS ==========")

print("\nSHOPEE:")
print(df_sp.head())

print("\nMERCADO LIVRE:")
print(df_ml.head())

print("\nAMAZON:")
print(df_az.head())



print("\n========== JUNTANDO TABELAS ==========")

df_vendas = pd.concat(
    [df_sp, df_ml, df_az],
    axis=0,
    ignore_index=True
)

# Limpar nomes dos produtos
df_vendas["produto"] = (
    df_vendas["produto"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Padronizar categorias
df_vendas["Categoria"] = (
    df_vendas["Categoria"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Converter preços para números
precos = (
    df_vendas["Preco"]
    .astype(str)
    .str.replace("R$", "", regex=False)
    .str.replace(" ", "", regex=False)
)

# Tratar separadores decimais brasileiros
precos = precos.str.replace(".", "", regex=False)
precos = precos.str.replace(",", ".", regex=False)

df_vendas["Preco"] = pd.to_numeric(
    precos,
    errors="coerce"
)

# Converter avaliações
df_vendas["Avaliacao"] = pd.to_numeric(
    df_vendas["Avaliacao"],
    errors="coerce"
)

# Converter vendas
df_vendas["Vendas"] = pd.to_numeric(
    df_vendas["Vendas"],
    errors="coerce"
)

# Converter datas
df_vendas["Data"] = pd.to_datetime(
    df_vendas["Data"],
    errors="coerce",
    dayfirst=True
)

# Produtos sem nome
sem_nome = df_vendas["produto"].eq("")

# Preços inválidos
preco_invalido = (
    df_vendas["Preco"].isna() |
    (df_vendas["Preco"] <= 0)
)

# Avaliações inválidas
avaliacao_invalida = (
    df_vendas["Avaliacao"].isna() |
    (df_vendas["Avaliacao"] < 0) |
    (df_vendas["Avaliacao"] > 5)
)

# Vendas inválidas
vendas_invalidas = (
    df_vendas["Vendas"].isna() |
    (df_vendas["Vendas"] < 0)
)

print("\n========== RELATÓRIO DE ERROS ==========")

print("Produtos sem nome:", sem_nome.sum())
print("Preços inválidos:", preco_invalido.sum())
print("Avaliações inválidas:", avaliacao_invalida.sum())
print("Vendas inválidas:", vendas_invalidas.sum())

erros = (
    sem_nome |
    preco_invalido |
    avaliacao_invalida |
    vendas_invalidas
)

rejeitados = df_vendas.loc[erros].copy()

validos = df_vendas.loc[~erros].copy()



print("\n========== RESULTADO FINAL ==========")

print("Registros originais:", len(df_vendas))
print("Registros válidos:", len(validos))
print("Registros rejeitados:", len(rejeitados))

print("\nPRODUTOS VÁLIDOS:")
print(validos)

print("\nPRODUTOS REJEITADOS:")
print(rejeitados)


validos.to_csv(
    "produtos_validos.csv",
    index=False,
    encoding="utf-8-sig"
)

rejeitados.to_csv(
    "produtos_rejeitados.csv",
    index=False,
    encoding="utf-8-sig"
)

df_vendas.to_csv(
    "produtos_consolidados.csv",
    index=False,
    encoding="utf-8-sig"
)


print("\n========== PROCESSAMENTO CONCLUÍDO ==========")

print("Arquivos gerados:")
print("1. produtos_validos.csv")
print("2. produtos_rejeitados.csv")
print("3. produtos_consolidados.csv")

print("\nTotal de produtos processados:", len(df_vendas))
