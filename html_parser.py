from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent

def parse_fbref_table(
    year: int,
    table_id: str,
    base_path: str = "flu_stats"
) -> pd.DataFrame:
    
    # file Path / caminho do arquivo
    html_path = BASE_DIR / base_path / f"flu_stats-{year}.html"
    if not html_path:
        raise FileNotFoundError("Caminho do html não encontrado.")
    
    
    # read the html / leitura do html
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "lxml")
        
    table = soup.find_table("table", {"id": table_id})
    
    if table is None:
        raise ValueError(f"\n{table_id} não foi encontrado")
    
    # cabeçalhos
    thead = table.find("thead")
    headers = []
    
    for th in thead.find_all("th"):
        header = th.get_text(strip=True)
        headers.append(header)
        
    if headers[0] == "Rk":
        headers = headers[1:]
        
    # extração das informações nas linhas
    
    rows = []
    tbody = table.find("tbody")
    
    for tr in tbody.find_all("tr"):
        if "class" in tr.attrs and "thead" in tr["class"]:
            continue
        
        row = []
        for td in tr.find_all("td"):
            text = td.get_text(strip=True)
            text = re.sub(r"[^\d\.\-]", "", text) if re.search(r"\d", text) else text
            row.append(text)
            
        if row:
            rows.append(row)

# criação do dataframe

    df = pd.DataFrame(rows, columns=headers)

    df = df.apply(pd.to_numeric, errors="ignore")
    
    df["season"] =  year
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


