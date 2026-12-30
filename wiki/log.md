# 工作紀錄

## 離線知識邊界
- 使用者確認來源清單後，來源摘要已提交至 Git（`8768a41`）；使用者要求自來源整理完成起不再修改原始資料或上網搜尋。
- 後續整理只使用已鎖定的原始資料；製作簡報時只使用已提交的 Wiki 內容。

## 本批 ingest
- 使用官方角色介紹與講談社書籍介紹，建立各自的來源筆記，以及角色、日常概念頁。[raw/01_official_characters.md](../raw/01_official_characters.md) [raw/02_kodansha_volume1.md](../raw/02_kodansha_volume1.md)
- 來源抓取日期均為 2026-12-30。[raw/01_official_characters.md](../raw/01_official_characters.md) [raw/02_kodansha_volume1.md](../raw/02_kodansha_volume1.md)
- 執行 `scripts/wiki_lint.py`，結構檢查通過；此檢查不判定事實語意是否忠於來源。

## 動畫與電影批次
- 使用電視動畫及電影的官方摘要，建立來源筆記與媒體概念頁。[raw/04_anime_official.md](../raw/04_anime_official.md) [raw/05_movie_official.md](../raw/05_movie_official.md)
- 首次結構檢查因資料差異頁的網址與引用之間沒有空白而失敗；修正該頁後重新執行通過。

## 遊戲與設施批次
- 使用遊戲新聞稿及體驗設施官方摘要，建立來源筆記與體驗概念頁。[raw/06_game_release.md](../raw/06_game_release.md) [raw/07_chiikawa_park.md](../raw/07_chiikawa_park.md)
- 執行原有 Wiki 結構檢查，結果通過。

## 媒體解說批次
- 使用 MANTANWEB 的已鎖定摘要補充起源與世界觀，並更新新手指南及來源對照。[raw/03_mantan_origin_world.md](../raw/03_mantan_origin_world.md)
- 執行原有 Wiki 結構檢查及新增的來源、連結與個資格式檢查，結果通過；這些自動檢查不保證能識別所有個資或驗證事實。
