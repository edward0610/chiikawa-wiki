# Chiikawa LLM Wiki / AGENTS

## 1. Mission
Build a verifiable Traditional-Chinese LLM Wiki and an 8–10-slide interactive HTML presentation for a complete beginner. The topic is Chiikawa. Use only approved, locally stored sources in `raw/`; do not invent facts or mix in external knowledge.

## 2. Audience and tone
- Audience: complete beginners unfamiliar with Chiikawa.
- Language: Traditional Chinese.
- Tone: friendly, clear, approachable, and explanatory.
- Use Japanese names where helpful, but explain unfamiliar terms.

## 3. Wiki scope
The Wiki must contain at least these page types:
- Character pages
- World and location pages
- Character relationships and terminology
- Classic events or plot-development pages

Additional pages may be added only when supported by `raw/`. Related Wiki pages must total at least 3; if fewer than 3, stop and report the blocker.

## 4. Citation and provenance
- Cite every factual claim with a source identifier anchored to `raw/`.
- For each source, record title, URL, fetch date as `YYYY-MM-DD`, relevant section or paragraph, and raw filename.
- Wiki pages must include a provenance block or section with the source ID and fetch date.
- Every number must have a source, publication date, or fetch date that makes it traceable.
- Do not leave TODO, placeholder, or unresolved claim markers.
- Internal Markdown links must resolve to existing project files.

## 5. Source policy
Preferred sources:
- Official works, publishers, or authorized platforms.
- Reputable news and media.
- Academic or industry research.
- Official social or producer announcements.
- General reference encyclopedias.

Do not prefer or rely on:
- Unsigned or anonymous posts.
- Exaggerated personal social-media claims.
- AI-generated articles without citations.
- SEO farms or ad-driven pages.
- Pirated, unauthorized, or personal-data pages.
- Fan Wikis unless claims can be independently traced to official or reputable primary sources.

## 6. Conflict and freshness
- If sources conflict, prefer official and newer sources.
- Preserve the disagreement, dates, and revision differences in the page.
- Mark a claim as unresolved instead of silently choosing it.
- Any source may be used if verifiable, reachable, and traceable by section or paragraph.
- No absolute freshness cutoff is required; historical facts retain their original publication dates.
- If a claim cannot be supported by approved sources, omit it.

## 7. Approved source list
1. Chiikawa official international site: https://www.chiikawaofficial.com/
2. Chiikawa official information: https://chiikawa-info.jp/
3. Kodansha volume 1: https://www.kodansha.co.jp/comic/products/0000349299
4. ORICON NEWS report: https://www.oricon.co.jp/news/2473229/full/
5. MANTANWEB guide: https://mantan-web.jp/article/20260921dog00m200020000a.html
6. Kodansha official picture book: https://www.kodansha.co.jp/book/products/0000389131

Do not fetch or add a source outside this confirmed list without explicit user confirmation.

## 8. Ingestion and Git
- Process sources in batches of 1–2 articles.
- Prefer official/authoritative sources first, then media and encyclopedias.
- After each batch, write or update the relevant Wiki page and run the Wiki linter.
- Commit raw data only after the user has reviewed and confirmed the source list.
- Suggested commit stages: raw after confirmation, one commit per Wiki batch, and one final commit after presentation verification.
- Commit only project outputs and scripts; do not commit secrets or personal data.

## 9. Offline knowledge boundary
After `raw/` has been confirmed and committed, the workflow is offline:
- `wiki/` and only its checked-in facts are the sole knowledge source.
- HTML presentation creation may use the Wiki only.
- Do not run web search, fetch pages, or add external facts after this lock.
- Record the lock in `wiki/log.md` and `report.md`.
- The boundary is reversible only by explicit user re-opening of source collection.

## 10. Graph and loop limits
Use file-based workflow nodes. Each node has explicit input files, output files, allowed reading, prohibited actions, return route, and revision limit.
- Maximum correction loops per node: 2.
- Maximum correction loops for a full round: 3.
- If the Wiki has fewer than 3 related pages, stop.
- Return to the most specific failed page/node rather than rewriting unrelated work.
- Stop after a node or round reaches its limit and report exact failures.

## 11. Required workflow outputs
Maintain separate skill/workflow files only when needed. The only control rule file is this `AGENTS.md`.
Required project areas:
- `raw/`: source captures and source manifests.
- `wiki/`: source pages, concepts, entities, syntheses, index, and log.
- `scripts/`: executable Python validation scripts.
- `presentation.html`: final interactive presentation.
- `report.md`: real execution and verification evidence.

## 12. Wiki lint
The executable Wiki linter must check:
- At least 3 Wiki pages exist.
- Every page has at least one provenance/source anchor.
- Numbers have traceable dates or source IDs.
- No TODO or placeholder text remains.
- Internal links resolve.
- UTF-8 text and traditional-Chinese-compatible content are readable.
- No post-lock external source or prohibited web-research marker exists.

## 13. Presentation checks
The executable presentation checker must check:
- 8–10 slides.
- Slide facts map to cited Wiki pages.
- Previous/next controls work.
- Keyboard navigation works.
- Character-card expansion works.
- Terminology tooltips work.
- Progress indicator and page number are present.
- No duplicate or empty slides.
- No missing/invalid local links or obvious console-error-prone issues.
- Structure is beginner-friendly and includes a clear learning journey.

## 14. report.md requirements
Record:
- Fetch/creation history.
- One real failed check and return to a specific Wiki page.
- Ingest batch results.
- Validation commands and exit codes.
- Before/after correction differences.
- Final slide-to-Wiki mapping.
- Offline lock and boundary compliance.

## 15. Independent review
Do not perform a final “independent” self-review. The final package and cited Wiki pages will be reviewed in a new conversation.
