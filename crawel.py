from copy import copy
from io import StringIO

import pandas as pd
import requests
from openpyxl import load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font


def add_calculated_columns(output_file):
    wb = load_workbook(output_file)
    ws = wb.active

    restored_yield_col = 10

    if ws.cell(row=1, column=restored_yield_col).value == "還原殖利率":
        ws.delete_cols(restored_yield_col, 1)

    ws.insert_cols(restored_yield_col, 1)
    ws.cell(row=1, column=restored_yield_col).value = "還原殖利率"

    for row in range(2, ws.max_row + 1):
        cell = ws.cell(row=row, column=restored_yield_col)
        cell._style = copy(ws.cell(row=row, column=restored_yield_col - 1)._style)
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

    for col in range(ws.max_column, 0, -1):
        if ws.cell(row=1, column=col).value == "0050":
            ws.delete_cols(col, 1)

    etf_0050_col = ws.max_column + 1
    ws.insert_cols(etf_0050_col, 1)
    ws.cell(row=1, column=etf_0050_col).value = "0050"

    for row in range(2, ws.max_row + 1):
        cell = ws.cell(row=row, column=etf_0050_col)
        cell._style = copy(ws.cell(row=row, column=etf_0050_col - 1)._style)
        cell.value = (
            f'=AND(VALUE(A{row})>=2800,'
            f'OR(ISNUMBER(SEARCH("金",B{row})),'
            f'ISNUMBER(SEARCH("銀",B{row})),'
            f'ISNUMBER(SEARCH("證",B{row}))))'
        )
        cell.number_format = "General"

    ws.column_dimensions[ws.cell(row=1, column=etf_0050_col).column_letter].width = 12
    wb.save(output_file)


def scrape_wespai_to_excel(url, output_file):
    print(f"正在抓取資料: {url} ...")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            response.encoding = "utf-8"
            print("抓取成功，正在解析表格...")

            tables = pd.read_html(StringIO(response.text))

            if tables:
                df = tables[0]
                print(f"成功讀取資料，共 {len(df)} 筆。")
                print("正在寫入 Excel...")

                df.to_excel(output_file, index=False, engine="openpyxl")
                add_calculated_columns(output_file)

                print(f"完成，檔案已儲存為: {output_file}")
            else:
                print("找不到表格資料。")
        else:
            print(f"請求失敗，狀態碼: {response.status_code}")

    except Exception as e:
        print(f"發生錯誤: {e}")


if __name__ == "__main__":
    target_url = "https://stock.wespai.com/rate115"
    file_name = "stock_rate115.xlsx"

    scrape_wespai_to_excel(target_url, file_name)
