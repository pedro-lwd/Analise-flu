import pandas as pd 
from html_parser import parse_fbref_table

FBREF_TABLES = {
    "standard": "stats_standard",
    "shooting": "stats_shooting",
    "passing": "stats_passing",
    "passing_types": "stats_passing_types",
    "defense": "stats_defense",
    "possession": "stats_possession"
}


def load_season_data(year:int) -> pd.DataFrame:
    print(f"iniciando tabela no ano {year}")
    print(f"tabelas fbref {FBREF_TABLES}")
    
    dfs = []
    
    for prefix, table_base in FBREF_TABLES.items():
        table_id = f"{table_base}_{str(24)}"
        df = parse_fbref_table(year, table_id)
        
        print(f"tabela {prefix}")
        print(f"colunas antes dos prefixos {df.columns.tolist()}")
        print(f"{df.shape}")
        
        df = df.add_prefix(f"{prefix}_")
        
        
        print(f"colunas depois do prefixo {df.columns.tolist()}")
        df.rename(columns={
            f"{prefix}_player_id": "player_id",
            f"{prefix}_player_name": "player_name",
            f"{prefix}_team": "team",
            f"{prefix}_season": "season"
        }, inplace=True)
        
        
        dfs.append(df)
        
        if not dfs:
            raise RuntimeError("nenhuma tabela carregada")
    # progressive merge a    
    base_df = dfs[0]
    for df in dfs[1:]:
        
        cols_to_drop = [col for col in df.columns if col in base_df.columns and col not in ["player_id", "season"]]
        
        if cols_to_drop:
            print(f"retirando colunas duplicadas das tabelas 2°: {cols_to_drop}")
            df = df.drop(columns=cols_to_drop)
        
        common_cols = set(base_df.columns) & set(df.columns)
        if not {"player_id", "season"}.issubset(common_cols):
            print(f"{Warning} chaves ausentes no merge, continuando a tabela")
            continue
        base_df = base_df.merge(
            df,
            on=["player_id","season"],
            how="left"
        )
        
    return base_df