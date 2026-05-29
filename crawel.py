from copy import copy
from io import StringIO

import pandas as pd
import requests
from openpyxl import load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font


def add_calculated_columns(output_file):
    """重新開啟匯出的工作簿，加入股票計算欄位。"""
    wb = load_workbook(output_file)
    ws = wb.active

    restored_yield_col = 10

    # 重建還原殖利率欄，避免重複執行時欄位累加。
    if ws.cell(row=1, column=restored_yield_col).value == "還原殖利率":
        ws.delete_cols(restored_yield_col, 1)

    ws.insert_cols(restored_yield_col, 1)
    ws.cell(row=1, column=restored_yield_col).value = "還原殖利率"

    for row in range(2, ws.max_row + 1):
        # 沿用左側欄位樣式，讓新增欄位維持原本版面。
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

    # 重跑時先移除舊輔助欄，避免欄位重複新增。
    for col in range(ws.max_column, 0, -1):
        if ws.cell(row=1, column=col).value in ("金", "樸玉"):
            ws.delete_cols(col, 1)

    last_header_col = max(
        col for col in range(1, ws.max_column + 1) if ws.cell(row=1, column=col).value
    )
    finance_col = last_header_col + 1
    ws.cell(row=1, column=finance_col).value = "金"

    puyu_col = finance_col + 1
    ws.cell(row=1, column=puyu_col).value = "樸玉"

    puyu_codes = (
        "1102,1104,1210,1215,1216,1225,1227,1229,1231,1232,1319,1342,"
        "1402,1416,1419,1436,1442,1476,1477,1503,1513,1514,1525,1535,"
        "1537,1558,1568,1582,1590,1597,1603,1612,1615,1618,1702,1707,"
        "1709,1712,1713,1714,1720,1722,1723,1731,1733,1734,1736,1737,"
        "1752,1760,1773,1783,1789,1795,1817,2006,2010,2013,2015,2020,"
        "2049,2062,2105,2107,2108,2109,2206,2211,2247,2248,2250,2312,"
        "2329,2347,2348,2355,2364,2377,2385,2387,2393,2395,2397,2414,"
        "2420,2421,2423,2427,2428,2432,2436,2439,2441,2442,2451,2453,"
        "2458,2467,2471,2472,2477,2478,2480,2488,2496,2501,2504,2511,"
        "2515,2520,2530,2534,2535,2540,2543,2545,2546,2597,2605,2606,"
        "2612,2617,2633,2636,2707,2723,2727,2753,2812,2820,2832,2836,"
        "2845,2850,2852,2897,2903,2906,2912,2915,2945,3010,3014,3015,"
        "3023,3024,3026,3028,3029,3031,3035,3036,3042,3046,3052,3090,"
        "3130,3338,3406,3413,3416,3501,3515,3583,3588,3592,3596,3617,"
        "3622,3652,3702,3705,3716,4104,4106,4119,4137,4164,4532,4536,"
        "4552,4557,4560,4571,4576,4581,4583,4588,4755,4766,4770,4771,"
        "4904,4912,4915,4935,4938,4942,4952,4961,4994,5258,5285,5288,"
        "5292,5306,5388,5434,5471,5515,5519,5534,5607,5871,5876,6005,"
        "6024,6128,6136,6176,6184,6192,6205,6206,6214,6224,6235,6239,"
        "6257,6271,6278,6285,6409,6412,6414,6415,6416,6472,6491,6525,"
        "6526,6581,6585,6592,6605,6606,6670,6689,6691,6715,6754,6756,"
        "6768,6771,6776,6782,6789,6790,6792,6807,6861,6873,6914,6936,"
        "6937,6944,6951,7631,8016,8070,8081,8103,8112,8114,8163,8213,"
        "8215,8261,8341,8367,8422,8438,8442,8454,8462,8463,8464,8482,"
        "8487,8926,9802,9907,9910,9911,9917,9927,9930,9938,9939,9941,"
        "9942,9958"
    )

    for row in range(2, ws.max_row + 1):
        # 沿用相鄰欄位樣式，讓輔助欄維持原本版面。
        cell = ws.cell(row=row, column=finance_col)
        cell._style = copy(ws.cell(row=row, column=finance_col - 1)._style)
        cell.value = (
            f'=AND(VALUE(A{row})>=2800,'
            f'OR(ISNUMBER(SEARCH("金",B{row})),'
            f'ISNUMBER(SEARCH("銀",B{row})),'
            f'ISNUMBER(SEARCH("證",B{row}))))'
        )
        cell.number_format = "General"

        puyu_cell = ws.cell(row=row, column=puyu_col)
        puyu_cell._style = copy(ws.cell(row=row, column=puyu_col - 1)._style)
        puyu_cell.value = f"=ISNUMBER(MATCH(VALUE(A{row}), {{{puyu_codes}}}, 0))"
        puyu_cell.number_format = "General"

    ws.column_dimensions[ws.cell(row=1, column=finance_col).column_letter].width = 12
    ws.column_dimensions[ws.cell(row=1, column=puyu_col).column_letter].width = 12
    wb.save(output_file)


def scrape_wespai_to_excel(url, output_file):
    """抓取目標頁面，解析第一個表格並寫入工作簿。"""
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
                # 只匯出第一個表格，因為這是本腳本使用的股票清單。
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
