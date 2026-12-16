---
title: "AI x BDD 學習筆記 01：如何讓 AI 不必每次重新學習工作方式？"
date: 2026-12-16
last_modified_at: 2026-12-16
description: "從日常 AI Coding 的經驗出發，了解為什麼 AI 容易誤解需求、如何把反覆修正的經驗整理成 Skill，以及如何確認技能真的有用。"
categories: [code]
tags: [ai-agent, maintainability, code-review]
---

使用 AI 寫程式時，我們可能都有類似的經驗：第一次交代需求，AI 做出來的東西不太符合預期；經過幾次修正，終於得到滿意的結果。但換到下一個任務，又得重新說明一遍。

在學習水球軟體學院的《AI x BDD：規格驅動全自動開發術》第一章時，我開始思考：既然已經教過 AI 怎麼做，為什麼不把這些經驗留下來，讓下次可以直接使用？[^course]

## 為什麼 AI 容易做錯？

假設我請 AI 修改訂單頁面：「金額顯示到小數點後兩位。」

這句話看似簡單，卻有幾個問題沒有說清楚：

- 是只改畫面顯示，還是連資料庫的金額也要改？
- 是最後才四捨五入，還是每次計算都要四捨五入？
- 原本的 API 回傳值需要改嗎？

如果我沒有說明，AI 就可能自行做決定。這就是所謂的「腦補」。其實，不只是 AI，人類工程師也可能對同一句需求有不同理解。

所以 Vibe Coding（用自然語言直接告訴 AI 要做什麼）的問題，不是 AI 一定會寫錯，而是我們往往沒有事先定義怎樣才算做對。

## 把每次教 AI 的經驗留下來

<figure>
  <a href="https://github.com/user-attachments/assets/b4f6aa3f-6a60-4d69-a514-2d19a814a2f9">
    <img src="https://github.com/user-attachments/assets/b4f6aa3f-6a60-4d69-a514-2d19a814a2f9" alt="從實際任務保存成果與失敗、分析差距、封裝方法到新對話獨立驗證，失敗時回到流程迭代。" width="1320" height="600" loading="lazy">
  </a>
  <figcaption>圖 1｜從一次實際工作中找出可重複使用的方法。</figcaption>
</figure>

我平常可能會請 AI 先閱讀需求、檢查哪些程式會被影響、提出修改方案，最後才實作與測試。這些步驟如果每次都要重新交代，其實很浪費時間。

不妨從已經成功的對話中找出自己反覆使用的指令：

1. 先讓 AI 完成一個真實任務。
2. 回頭看看過程中自己修正了哪些地方。
3. 請 AI 把有效的指令整理成一份提示詞檔案（Prompt File）。
4. 開啟新對話，用另一個類似需求測試這份檔案。
5. 如果還有問題，就繼續修正，而不是每次重新開始。

有些 AI 工具提供 Fork 或 Rewind 功能，可以從原本的對話分支出去或回到較早的位置，方便重新整理經驗。

### 與 AI 合作時，記住三件事

| 步驟 | 怎麼做 |
| --- | --- |
| 提案 | 先請 AI 告訴我打算怎麼修改。 |
| 約束 | 告訴 AI 哪些東西不能改，例如不能改變 API 回傳格式。 |
| 回饋 | 檢查 AI 做出來的結果，不符合預期就指出要修正的地方。 |

這三件事不需要一次做完。開發的每個步驟都可以重複這樣的合作方式，直到結果符合需求。

## AI 為什麼會忘記一開始的指令？

可以把 Context Window（上下文視窗）想成 AI 的工作桌。桌面能放的東西有限，放入新的需求、程式碼和工具結果之後，剩餘空間就會變少。

有些 AI 工具在對話變得很長時，會將早期內容整理成摘要，騰出空間給新的資訊。經過幾次壓縮，一開始交代的細節可能就不再完整。

例如我明明在對話開頭要求「不要修改 API 格式」，但過了幾十輪討論後，AI 可能不再充分注意到這項限制。

因此，重要的規則不應只放在對話裡，而應另外保存成 AI 可以重新讀取的文件。這也是 Skill 很有價值的原因之一。

## Skill 就像一份 AI 的工作說明書

<figure>
  <a href="https://github.com/user-attachments/assets/325ae35b-bad3-4570-b0ca-2b768305cd6c">
    <img src="https://github.com/user-attachments/assets/325ae35b-bad3-4570-b0ca-2b768305cd6c" alt="三層技能資源：Metadata 用於辨識，SKILL.md 提供操作規則，參考文件與腳本按需取得；上下文成本受載入機制影響。" width="1320" height="600" loading="lazy">
  </a>
  <figcaption>圖 2｜AI 先找出需要的技能，再閱讀相關的工作說明。</figcaption>
</figure>

假設我經常請 AI 讀取 Jira 需求，並整理出待確認的問題。我可以把這套工作方法做成一個 Skill，之後不必每次都重新解釋怎麼分析。

Skill 最基本只需要一個目錄與一份 `SKILL.md` 檔案。[^skill-spec]

```text
skills/
└── read-jira-requirement/
    └── SKILL.md
```

這份檔案主要分成兩個部分：

- **Metadata（名稱與描述）**：告訴 AI 這是做什麼用的，以及什麼時候應該使用。
- **Instructions（工作指令）**：實際告訴 AI 要怎麼做。

如果方法還需要用到範本、參考資料或自動化程式，也可以放進技能目錄，讓 AI 在真正需要時再讀取。

這種做法叫做漸進式揭露（Progressive Disclosure）。就像平常不需要把整本操作手冊背起來，只要知道在哪裡找到正確的章節即可。

### 技能越多越好嗎？

不一定。AI 通常還是需要先知道有哪些技能可用，因此技能的名稱與描述也會占用上下文空間。

課程建議一開始可以將常用技能控制在約 20～30 個，再依照實際情況調整。這不是工具的硬性數量上限，也不代表超過就一定不能使用。

## 用 Skill Creator 建立與改善技能

<figure>
  <a href="https://github.com/user-attachments/assets/603b8bf6-7778-4455-9ace-67d01d4b076b">
    <img src="https://github.com/user-attachments/assets/603b8bf6-7778-4455-9ace-67d01d4b076b" alt="同一組測試案例分流至未使用技能或舊版基準及候選技能，最後比較正確性、觸發準確度、時間、Token 和人工評語。" width="1320" height="600" loading="lazy">
  </a>
  <figcaption>圖 3｜比較使用技能前後的結果，確認是否真的有幫助。</figcaption>
</figure>

我們不一定要從空白檔案開始寫 Skill。Skill Creator 可以協助整理需求、建立技能，以及測試和改善既有技能。

但建立完成不代表它真的有用。可以讓 AI 使用同一個需求，分別在沒有 Skill 和有 Skill 的情況下執行，再比較結果。修改舊技能時，也可以拿新舊版本做比較。Anthropic 公開的 Skill Creator 就提供這類評估方式。[^skill-creator]

例如一個「讀取 Jira 需求」的 Skill，可以確認：

- AI 是否確實讀取了指定的需求？
- 資訊不完整時，AI 是否會提出問題，而不是自行猜測？
- 使用 Skill 後，是否減少了我需要重新解釋或修正的次數？

不需要第一天就建立龐大的自動化測試系統。先從幾個常見的任務開始，確認它能穩定產出自己想要的結果，再慢慢擴充。

## 這一章帶給我的收穫

我認為最值得記住的不是如何把 Prompt 寫得更長，而是如何找出自己每天反覆進行的工作，把已經驗證有效的方法留下來。

當 AI 再次犯錯，我可以回頭檢查究竟是需求不清楚、工作流程有問題，還是技能的指令需要改善。

**讓每次 AI 協作的經驗，都能幫助下一次的工作。** 這樣才能逐漸建立真正適合自己的 AI 開發流程，而不是每次從頭教起。

## 參考資料

[^course]: [AI x BDD：規格驅動全自動開發術](https://waterballsa.tw/ai-bdd/) — 水球軟體學院。
[^skill-spec]: [Agent Skills Specification](https://agentskills.io/specification) — Agent Skills 公開規格。
[^skill-creator]: [Skill Creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) — Anthropic 技能建立與評估方法。

1. 引用資料由系統自動產生
{:footnotes}

本文為個人學習整理與自行設計的示例，非課程講義或逐字稿；圖解皆重新繪製。

## 更新紀錄

| 日期 | 更新內容 |
| --- | --- |
| 2026-12-16 | 初版發布 |
{: .update-history}
