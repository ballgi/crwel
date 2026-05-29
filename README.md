# Stock Crawler

這是一個用 Python 撰寫的股票資訊抓取程式，會從 Wespai 抓取股票資料並輸出成 Excel 檔案。

## 功能
- 從 `https://stock.wespai.com/rate115` 抓取股票資料
- 讀取網頁上的第一個 HTML 表格
- 將資料輸出成 `stock_rate115.xlsx`
- 新增股票分析用的 Excel 計算欄位
- 套用基本欄寬、百分比格式與條件格式

## 環境需求
- Python
- `pandas`
- `requests`
- `openpyxl`

安裝套件：

```powershell
pip install pandas requests openpyxl
```

## 使用方式
直接執行主程式：

```powershell
python crawel.py
```

或使用 Windows 批次檔：

```powershell
.\run_crawel.bat
```

預設輸出檔案：

```text
stock_rate115.xlsx
```

## 專案檔案
- `crawel.py`：主要抓取與 Excel 後處理程式
- `run_crawel.bat`：Windows 執行捷徑
- `agents.md`：給 AI agent 接手本專案時使用的工作規範

## 注意事項
- 程式依賴來源網頁的表格結構。
- Excel 公式依賴固定欄位位置。
- 修改欄位、公式或輸出格式後，請確認產出的 Excel 是否符合預期。
