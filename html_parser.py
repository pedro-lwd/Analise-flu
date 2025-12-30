from bs4 import BeautifulSoup, Comment
import pandas as pd
from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent


def _uncomment_tables(soup: BeautifulSoup) -> BeautifulSoup:
    for comment in soup.find_all(string=lambda t: isinstance(t, Comment)):
        if "<table" in comment:
            comment_soup = BeautifulSoup(Comment, "lxml")
            soup.append(comment_soup)
    return soup
    
NON_NUMERIC_COLS = {
    "player",
    "nationality",
    "position",
    "team",
}
    
def safe_to_numeric(series: pd.Series) -> pd.Series:
    try:
        return pd.to_numeric(series)
    except (ValueError, TypeError):
        return series
    
def parse_fbref_table(
    year: int,
    table_id: str,
    base_path: str = "flu_stats"
) -> pd.DataFrame:
    
    # file Path / caminho do arquivo
    html_path = BASE_DIR / base_path / f"flu_stats-{year}.html"
    if not html_path.exists:
        raise FileNotFoundError("Caminho do html não encontrado.")
    
    
    # read the html / leitura do html
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "lxml")
        
        
    soup = _uncomment_tables(soup)    
        
    # tabelas    
    table = soup.find("table", {"id": table_id})
    
    if table is None:
        raise ValueError(f"Tabela '{table_id}' não encontrada no HTML {year}")

        
        
    
    # cabeçalhos
    
    thead = table.find("thead")
    
    header_row = thead.find_all("tr")
    
    final_header_row = header_row[-1]

    headers = []
    for th in final_header_row.find_all("th"):
        stat = th.get("data-stat")
        if stat:
            if stat == "player":
                headers.append("player_id")
                headers.append("player_name")
            
            else:
                headers.append(stat)
        
    if headers and headers[0] == "rk":
        headers = headers[1:]
        
    # extração das informações nas linhas
    
    rows = []
    tbody = table.find("tbody")
    
    for tr in tbody.find_all("tr"):
        if tr.get("class")  and "thead" in tr["class"]:
            continue
        
        row = []
        
        for stat in headers:
            if stat in ["player_id", "player_name"]:
                continue
                
            cell = tr.find(["td", "th"], {"data-stat": stat})
            row.append(cell.get_text(strip=True) if cell else None)
        
        
        player_cell = tr.find(["td", "th"], {"data-stat": "player"})
        if player_cell:
            player_id = player_cell.get("data-append-csv")  
            player_name = player_cell.get("csk")  
            row = [player_id, player_name] + row
        else:
            row = [None, None] + row
        
        rows.append(row)  

           
    

# criação do dataframe
    df = pd.DataFrame(rows, columns=headers)
    df = df.apply(safe_to_numeric)
    df["season"] = year

    return df


















# import pandas as pd
# from bs4 import BeautifulSoup

# def load_fbref_html(path: str):
#     with open(path, "r", encoding="utf-8", errors="ignore") as f:
#         soup = BeautifulSoup(f, "html.parser")
        
#     comments = soup.find_all(
#         string=lambda text: isinstance(text, str) and "<table" in text
#     )
    
#     return comments

# def extract_table(comments, table_prefix:str) -> pd.DataFrame:
#     for c in comments:
#         if table_prefix in c:
#             soup = BeautifulSoup(c, "html.parser")
#             table = soup.find("table", id=lambda x:x and x.startswith(table_prefix))
            
#             if table is not None:
#                 return pd.read_html(str(table))[0]
               
        
#     return ValueError(f"the table, {table_prefix}, was not found.")




# def only_flu(df):
#     return df[df["Squad"] == "Fluminense"]


