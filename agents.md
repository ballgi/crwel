# AI Agent Instructions

## 角色定位
你正在協助維護一個小型 Python 股票資料抓取專案。這個專案目前會從 `https://stock.wespai.com/rate115` 抓取股票表格，輸出成 `stock_rate115.xlsx`，並用 `openpyxl` 做 Excel 後處理。

## 開始工作前
- 先閱讀 `crawel.py`，確認目前流程後再修改。
- 修改公式、欄位位置、輸出檔名之前，先確認既有 Excel 輸出假設。
- 除非使用者明確要求，維持目前單一腳本的工作方式。

## 修改原則
- 只修改完成任務所需的檔案、函式與行數。
- 不做無關的重構、格式整理、依賴調整或額外清理。
- 預設保留目前行為，包含來源網址、輸出檔名、Excel 公式與格式。
- 如果需求會影響 Excel 欄位，務必確認插入欄與刪除欄是否會影響後續公式。

## 專案事實
- 主程式：`crawel.py`
- 預設網址：`https://stock.wespai.com/rate115`
- 預設輸出：`stock_rate115.xlsx`
- 核心套件：`requests`、`pandas`、`openpyxl`
- Windows 執行捷徑：`run_crawel.bat`

## 重要流程
1. `scrape_wespai_to_excel` 發送網頁請求。
2. `pandas.read_html` 從回應內容讀取 HTML 表格。
3. 程式只匯出第一個表格到 Excel。
4. `add_calculated_columns` 重新開啟工作簿。
5. 程式刷新 `還原殖利率` 欄位。
6. 程式刷新 `0050` 輔助欄位。
7. 儲存工作簿。

## 註解規則
- 只在不直覺的商業邏輯或脆弱的 Excel 欄位處理上補註解。
- 註解要短，說明目的即可。
- 不要註解明顯的 Python 語法。

## 驗證方式
- 如果環境有 Python，程式碼修改後優先做語法檢查。
- 如果環境沒有 Python，清楚告知使用者無法在本機驗證。
- 若修改 Excel 行為，盡量執行腳本或檢查產出的工作簿。

## Git Commit
- 進行 git commit 時，commit message 先參考 `gitCommit.md` 的格式與規則。
