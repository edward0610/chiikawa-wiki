# 階段執行紀錄

- 離線邊界：本階段的事實僅使用已提交的 Wiki，未讀原始資料或連網。
- A 檢索：建立 [sources.md](sources.md)，記錄四篇相關頁與 Git 版本。
- B 覆蓋率：建立 [coverage.md](coverage.md)，四篇頁面均存在且已提交，符合至少三篇的門檻。
- C 證據卡：逐篇獨立建立 [角色](cards/characters.md)、[日常](cards/daily-life.md)、[媒體](cards/media.md)、[體驗](cards/experiences.md)證據卡。
- D 大綱：建立 [outline.md](outline.md)。
- 覆蓋率驗證：四篇來源均以 `git cat-file -e` 驗證存在於目前提交；`git diff --exit-code HEAD -- wiki raw` 退出碼為 0。
- 檢查器測試：`python -B -m unittest discover -s scripts -p 'test_check_deck.py' -v`，三項測試通過、退出碼為 0；檢查器的語法檢查亦通過。
- 檢查器使用每頁 300 個非空白可見字元的靜態門檻；CSS、JavaScript 動態呈現、實際溢出及忠實度仍須另行驗證。
- F 逐頁稿修正重試：一輪；跨節點退回：一輪（G → F）。其他節點修正重試：零輪。
- E 人工確認：使用者回覆「大綱確認 OK」，記錄於 [approval.md](approval.md)。
- F 逐頁稿：依確認後大綱與證據卡建立 `drafts/slide_01.md` 至 `drafts/slide_09.md`，另有共用操作文字 `drafts/common.md`。
- F 結構檢查：實際檢查九份頁稿均有可見文字及存在的 Wiki 引用，每頁非空白文字未超過 300 字元，並確認尚未渲染 HTML；結果通過。此檢查不是獨立忠實度審查。
- G 獨立忠實度審查：使用者回傳逐頁審查結果及第四頁修改後複審通過結果，詳見 [review.md](review.md)；本對話未自行執行獨立審查。
- H 渲染：[deck.html](deck.html) 為本地單檔 HTML，包含樣式、腳本及對本機 Wiki 的相對連結。逐頁稿與 HTML 可見文字及來源標記逐頁比對，九頁均一致（忽略空白）；退出碼 0。

## I：簡報檢查第 1 輪

執行命令：`python -B scripts/check_deck.py`。實際終端機完整輸出：

```text
PASS slide count, Wiki citations, numeric matches, visible text limit, and HTML tag balance
exit code: 0
```

- 瀏覽器於本機檔案模式實測上一頁、下一頁、左右方向鍵、角色卡展開、鍵盤開啟術語提示、目錄跳頁、進度／頁碼及尾頁限制，均通過；測試期間未觀察到 JavaScript 錯誤或網路請求。
- 實測九頁於 1280 與 375 像素寬度沒有水平溢出；此結果不涵蓋所有瀏覽器與字型。
- 靜態檢查十二個本機 Wiki 引用連結皆指向存在的檔案；原始資料與 Wiki 沒有變更。

## 簡報與 Wiki 對照

| 頁面 | Wiki |
|---|---|
| 開場、吉伊卡哇、哈奇與小兔 | [主要角色](../wiki/entities/main-characters.md)；哈奇與小兔頁另引用[日常與世界](../wiki/concepts/daily-life.md) |
| 漫畫起源、動畫與電影 | [漫畫與影像作品](../wiki/concepts/media.md) |
| 友情、勞動與未知 | [日常與世界](../wiki/concepts/daily-life.md) |
| 遊戲與體驗設施 | [遊戲與設施](../wiki/concepts/experiences.md) |
| 回顧 | [主要角色](../wiki/entities/main-characters.md)、[日常與世界](../wiki/concepts/daily-life.md)、[遊戲與設施](../wiki/concepts/experiences.md) |

靜態檢查不能證明內容忠實度或涵蓋所有動態狀態。使用者表示已完成成品審查；本紀錄未收到該次成品審查的詳細結果。

使用者提供的 GitHub Actions 畫面顯示 Pages 建置與部署成功；簡報網址為 https://edward0610.github.io/chiikawa-wiki/topic-chiikawa/deck.html。本次未另行連線驗證公開網址。
