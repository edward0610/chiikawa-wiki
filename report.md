# 執行紀錄

## 離線知識邊界
- 使用者確認來源清單後，原始資料已提交至 Git（`8768a41`）；使用者要求從來源整理完成起，不再修改原始資料或上網搜尋。
- 本批 Wiki 使用已鎖定的官方角色與講談社書籍來源；簡報製作須只使用已提交的 Wiki 內容。[raw/01_official_characters.md](raw/01_official_characters.md) [raw/02_kodansha_volume1.md](raw/02_kodansha_volume1.md)

## 本批檢查
- `python -B scripts/wiki_lint.py`：退出碼 0；檢查頁數、來源錨點、數字同列引用、連結、編碼及指定離線標記。
- 檢查器的臨時測試首次因 PowerShell 管線傳遞中文字元的編碼問題失敗；將測試資料改為 Unicode 跳脫序列後重新執行，正常資料與缺引用、失效連結、待補文字、頁數不足的測試均通過。這不是 Wiki 頁面退回修正紀錄。
- 此腳本只做結構檢查，無法證明文字的語意正確，也無法證明執行過程完全沒有連網。

## 動畫與電影批次的退回紀錄
- `python -B scripts/wiki_lint.py` 首次退出碼 1：`wiki/syntheses/contradictions.md` 的兩個網址緊鄰引用，檢查器因此把引用一併辨識成網址。
- 退回該頁，在網址與引用間加入空白；重新執行同一命令，退出碼 0。原始資料沒有修改。

## 剩餘來源 ingest 與驗證
- 遊戲與設施兩篇為一批，MANTANWEB 為一批；每批完成後執行 `scripts/wiki_lint.py`，退出碼均為 0。
- `python3 scripts\lint_wiki.py`：退出碼 0；在執行該命令的 PowerShell 程序內，`python3` 指向現有的 Python 解譯器。
- 使用臨時測試資料驗證有效圖、映射、失效連結與錨點、孤島頁、疑似電郵、來源 metadata 及規則檔字數檢查，結果通過。
- 個資與事實檢查有侷限：格式比對無法辨識所有個資，也無法判定引用是否真正支持敘述；未對外連網且未修改原始資料。

## 簡報
- 簡報已依使用者提供的逐頁稿獨立審查意見修正第四頁並取得複審結果；逐頁稿與實際 HTML 文字比對通過。
- `python -B scripts/check_deck.py`：退出碼 0；本機瀏覽器互動測試通過。完整輸出、條件與簡報對照見 [簡報階段紀錄](topic-chiikawa/report.md)。
- 使用者提供的 GitHub Actions 畫面顯示 Pages 建置與部署成功；簡報網址為 https://edward0610.github.io/chiikawa-wiki/topic-chiikawa/deck.html。本次未另行連線驗證公開網址。
