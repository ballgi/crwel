import requests
import pandas as pd
import time
from copy import copy
from io import StringIO
from openpyxl import load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font


def add_restored_yield_column(output_file):
    wb = load_workbook(output_file)
    ws = wb.active

    if ws.cell(row=1, column=10).value == "還原殖利率":
        ws.delete_cols(10, 1)

    ws.insert_cols(10, 1)
    ws.cell(row=1, column=10).value = "還原殖利率"

    for row in range(2, ws.max_row + 1):
        cell = ws.cell(row=row, column=10)
        cell._style = copy(ws.cell(row=row, column=9)._style)
        cell.value = f"=(C{row}+E{row}/10*G{row})/G{row}"
        cell.number_format = "0.00%"

    ws.column_dimensions["J"].width = 13
    ws.conditional_formatting.add(
        f"J2:J{ws.max_row}",
        CellIsRule(
            operator="greaterThanOrEqual",
            formula=["0.05"],
            font=Font(color="FF0000"),
        ),
    )

    wb.save(output_file)

def scrape_wespai_to_excel(url, output_file):
    print(f"正在嘗試連接: {url} ...")
    
    # 1. 設置請求頭 (Headers)
    # 這一步至關重要，模擬真實流覽器，防止被網站攔截
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    try:
        # 2. 發送請求
        response = requests.get(url, headers=headers)
        
        # 檢查回應狀態碼 (200 表示成功)
        if response.status_code == 200:
            # 手動設置編碼，防止中文亂碼 (通常是 utf-8)
            response.encoding = 'utf-8'
            
            print("連接成功，正在解析表格資料...")
            
            # 3. 使用 Pandas 讀取網頁中的所有表格
            # read_html 返回的是一個 DataFrame 的列表
            tables = pd.read_html(StringIO(response.text))
            
            if tables:
                # 通常主要資料在第一個表格中，取 tables[0]
                df = tables[0]
                
                print(f"抓取成功！共找到 {len(df)} 筆數據。")
                print("正在寫入 Excel...")
                
                # 4. 另存為 Excel
                df.to_excel(output_file, index=False, engine='openpyxl')
                add_restored_yield_column(output_file)
                
                print(f"完成！檔已保存為: {output_file}")
            else:
                print("錯誤：在網頁中未找到任何表格 (<table> 標籤)。")
        else:
            print(f"請求失敗，狀態碼: {response.status_code}")
            
    except Exception as e:
        print(f"發生錯誤: {e}")

if __name__ == "__main__":
    target_url = "https://stock.wespai.com/rate115"
    file_name = "stock_rate115.xlsx"
    
    scrape_wespai_to_excel(target_url, file_name)
