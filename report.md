# 執行紀錄

## 離線知識邊界
- 使用者確認來源清單後，原始資料已提交至 Git（`8768a41`）；使用者要求從來源整理完成起，不再修改原始資料或上網搜尋。
- 本批 Wiki 使用已鎖定的官方角色與講談社書籍來源；簡報製作須只使用已提交的 Wiki 內容。[raw/01_official_characters.md](raw/01_official_characters.md) [raw/02_kodansha_volume1.md](raw/02_kodansha_volume1.md)

## 本批檢查
- `python -B scripts/wiki_lint.py`：退出碼 0；檢查頁數、來源錨點、數字同列引用、連結、編碼及指定離線標記。
- 檢查器的臨時測試首次因 PowerShell 管線傳遞中文字元的編碼問題失敗；將測試資料改為 Unicode 跳脫序列後重新執行，正常資料與缺引用、失效連結、待補文字、頁數不足的測試均通過。這不是 Wiki 頁面退回修正紀錄。
- 此腳本只做結構檢查，無法證明文字的語意正確，也無法證明執行過程完全沒有連網。
