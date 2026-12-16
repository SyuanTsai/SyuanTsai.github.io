---
title: "AI x BDD 學習筆記 01：從 Vibe Coding 到可驗證的 Agent Skills"
date: 2026-12-16
last_modified_at: 2026-12-16
description: "從 AI 開發的需求歧義出發，整理工作流程萃取、提案與約束、上下文管理、Agent Skills 按需載入及技能評估，建立可重複、可維護且能驗證成效的開發方法。"
categories: [code]
tags: [ai-agent, maintainability, code-review]
---

AI 能夠很快完成開發工作，但速度並不等於可靠性。尤其是在既有系統中，需求往往包含沒有寫下來的業務規則、例外情境與架構限制。當這些資訊沒有傳達清楚，人類與 AI 都可能用自己的假設補齊缺口。

這篇筆記從水球軟體學院《AI x BDD：規格驅動全自動開發術》的入門觀念出發，結合公開 Agent Skills 規格與工程實務，討論如何將一次性的 AI 協作逐步轉化為可重複執行、可驗證的能力。[^course]

## AI 的產出不是需求正確性的證明

假設需求是「調整訂單 API，讓回傳金額符合新的四捨五入規則」。如果沒有指出計算階段、顯示精度、既有契約及邊界條件，Agent 可能直接修改所有金額的計算方式，甚至改變其他 API 的行為。

問題並不單純是模型能力不足，而是執行者缺少判斷正確性的依據。需求應包含預期結果、不可變更的範圍，以及可以檢查的驗收條件。

| 需求不完整時 | 可驗證的工作方式 |
| --- | --- |
| 依賴執行者自行推測 | 顯式列出業務規則、假設與未知事項 |
| 看起來能運作就結束 | 用測試或具體證據確認成果 |
| 每次重新描述同一套操作 | 封裝已驗證的工作方式 |

Agent 能根據工具執行結果繼續調整行為，但也需要清楚的停止條件。若缺少必要資訊、權限或驗證依據，應先暫停或回報，而不是將未知結果當成成功。

## 從個人經驗萃取工作流程

<figure>
  <a href="https://github.com/user-attachments/assets/b4f6aa3f-6a60-4d69-a514-2d19a814a2f9">
    <img src="https://github.com/user-attachments/assets/b4f6aa3f-6a60-4d69-a514-2d19a814a2f9" alt="從實際任務保存成果與失敗、分析差距、封裝方法到新對話獨立驗證，失敗時回到流程迭代。" width="1320" height="600" loading="lazy">
  </a>
  <figcaption>圖 1｜以實際協作經驗建立並改善技能。</figcaption>
</figure>

可重複使用的流程，應該由真實任務中反推出來。先讓 AI 完成一次工作，觀察哪些操作需要反覆指示、哪些結果需要人工修正，再將有效的規則整理成 Prompt File。透過 Fork 或 Rewind 保留具代表性的對話，重新開啟沒有既有歷史的新對話，測試抽出的規則是否能獨立產生預期結果。

不需要一次把整個開發生命週期塞進一個提示詞。以既有 API 的調整為例，可以分別整理需求分析、影響範圍確認、實作、測試與審查的方法。各步驟的產出應能成為下一步的輸入。

真正值得保存的是可重複出現的問題及其解法。單次失敗可能需要修正輸入，不一定代表 Skill 應新增一條永久規則。

### 每個步驟都需要提案、約束與回饋

| 要素 | API 開發範例 |
| --- | --- |
| 提案（Proposal） | 列出可能的修正方案及影響範圍 |
| 約束（Constraint） | 不變更既有 Public API Contract；保留原始計算精度 |
| 回饋（Feedback） | 根據測試結果及審查證據修正方案 |

這三個要素不是只在任務開始時使用，而是可以套用在每個決策點。當執行結果與預期不一致，應回到問題所在的步驟修正。

## Context Window 與規則遺失

Context Window 是模型在一次推論中能處理的有限上下文。開發時間越長，歷史對話、程式碼、工具結果與新指令越容易累積。部分 Agent 工具會在接近容量限制時摘要或壓縮歷史內容，這可能讓先前的重要細節不再完整可見。

長期規則不應只存在於一次對話的開頭。將規則放入可重新讀取、具版本控制的文件或技能，能讓 Agent 在適當時機重新取得資訊。不過，這並不保證模型會自動遵循所有規則，仍需驗證行為及產出。

## Skill 如何管理上下文

<figure>
  <a href="https://github.com/user-attachments/assets/325ae35b-bad3-4570-b0ca-2b768305cd6c">
    <img src="https://github.com/user-attachments/assets/325ae35b-bad3-4570-b0ca-2b768305cd6c" alt="三層技能資源：Metadata 用於辨識，SKILL.md 提供操作規則，參考文件與腳本按需取得；上下文成本受載入機制影響。" width="1320" height="600" loading="lazy">
  </a>
  <figcaption>圖 2｜技能按照用途分層，避免一次載入全部細節。</figcaption>
</figure>

Agent Skills 公開規格將技能組織為獨立目錄，必備的 `SKILL.md` 同時包含 YAML Front Matter 與 Markdown 指令。模型可藉由名稱與描述發現技能，在選用後讀取指令，再按需使用資源。[^skill-spec]

```text
.agents/
└── skills/
    └── analyze-api-change/
        ├── SKILL.md
        ├── references/
        │   └── api-contract-rules.md
        ├── scripts/
        │   └── check_contract.py
        └── assets/
            └── impact-report-template.md
```

上述探索路徑為概念範例；不同 Agent 工具支援的安裝位置及載入行為可能不同。

```yaml
---
name: analyze-api-change
description: >
  分析既有 API 變更的影響範圍。
  適用於調整回傳格式、業務規則或資料契約時，
  在實作前檢查相依功能、未知事項與回歸風險。
---
```

名稱必須符合規格並與目錄一致；描述應同時交代功能與使用情境。主要指令適合保存流程與完成條件，詳細的業務知識、範本或程式則依需求獨立放置。

規格建議以漸進式揭露控制載入成本，並將主指令維持在約 500 行內。這是設計指引，不是所有工具共通的執行上限。[^skill-spec]

### 技能數量也需要管理

即使完整指令不會全部預先載入，技能的探索資訊仍有成本；描述過長或功能重疊也會讓 Agent 難以選擇合適的能力。

可先依專案情境控制啟用的技能數量，例如以二、三十個作為初期管理目標，再根據實際 Token 使用量與觸發情況調整。這不是官方硬性限制。重點是讓每個技能職責明確，而不是為了湊數量而拆分或合併功能。

## 用 Skill Creator 建立可驗證的技能

<figure>
  <a href="https://github.com/user-attachments/assets/603b8bf6-7778-4455-9ace-67d01d4b076b">
    <img src="https://github.com/user-attachments/assets/603b8bf6-7778-4455-9ace-67d01d4b076b" alt="同一組測試案例分流至未使用技能或舊版基準及候選技能，最後比較正確性、觸發準確度、時間、Token 和人工評語。" width="1320" height="600" loading="lazy">
  </a>
  <figcaption>圖 3｜在一致條件下比較基準與候選技能，不只檢查單次輸出。</figcaption>
</figure>

Skill Creator 可以協助建立、修改及測試技能。以 Anthropic 公開的 Skill Creator 為例，評估流程包含以相同任務比較使用技能與未使用技能的結果、對產出設定可檢查的條件，以及統計通過率、執行時間與 Token 消耗。它也提供技能描述的觸發評估。[^skill-creator][^trigger-eval]

新建技能時，基準可採用無技能的執行結果；更新既有技能時，則保留舊版作為基準。由於模型具有非確定性，應使用多個案例並視需要重複執行，而非只憑一次成功判斷技能可靠。

以下是自行設計的 API 影響分析技能測試清單，並非實際測試結果。

| 測試情境 | 驗收條件 |
| --- | --- |
| 修改既有 API 欄位 | 識別可能受影響的契約及相依功能 |
| 單純詢問 API 定義 | 不應誤觸發影響分析技能 |
| 缺少需求或程式碼 | 標記未知事項，不捏造結論 |
| 修改金額顯示邏輯 | 區分計算精度與顯示精度 |
| 技能版本更新 | 既有驗收案例不得無故退步 |

可以由固定程式判定的事項應優先採用程式驗證，例如 Schema、檔案格式或測試結果。需要理解規格與設計取捨的項目，再由 AI 或人工審查。這樣才能確認新增技能是否真正減少重工，而不只是增加更多提示詞。

## 將技能視為長期維護的工程資產

實務上，我會優先從重複頻率高、容易出錯且可驗證的工作開始，逐步建立技能庫。當規則改變時，回到原始工作方法與失敗案例，確認根因後更新技能，再以舊版與新版的輸出證據判斷是否改善。

對我而言，這一章最重要的收穫不是 Prompt 寫法本身，而是把個人經驗轉成可以被測試、重用及演進的工作流程。這也是後續探索規格驅動開發與 BDD 自動化之前，需要建立的基礎。

## 參考資料

[^course]: [AI x BDD：規格驅動全自動開發術](https://waterballsa.tw/ai-bdd/) — 水球軟體學院，學習主題來源。
[^skill-spec]: [Agent Skills Specification](https://agentskills.io/specification) — Agent Skills 公開格式與漸進式揭露規格。
[^skill-creator]: [Skill Creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) — Anthropic，技能建立與評估流程。
[^trigger-eval]: [Skill Creator Trigger Evaluation](https://github.com/anthropics/skills/blob/main/skills/skill-creator/scripts/run_eval.py) — Anthropic，技能觸發評估程式。

1. 引用資料由系統自動產生
{:footnotes}

本文為個人學習心得與公開技術資料的綜合整理，非課程講義或逐字稿。所有圖解與 API 範例均為自行重新設計，未使用課程原始圖像，也不代表實際執行成效。

## 更新紀錄

| 日期 | 更新內容 |
| --- | --- |
| 2026-12-16 | 初版發布 |
{: .update-history}
