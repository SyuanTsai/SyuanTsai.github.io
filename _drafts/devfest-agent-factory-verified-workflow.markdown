---
title: "DevFest Taipei 2026 - 博雅 302 - AI 不是魔法，是生產線：用 Agy 與各式驅動 (XDD) 打造你的「AI 軟體工廠」"
date: 2026-12-16
last_modified_at: 2026-12-16
description: "整理 AI 軟體工廠演講分享的規格先行、Agent 分工、獨立驗收、MCP 權限限制及模型成本控制，呈現講者的工作流程與案例。"
categories: [code]
tags: [code-review, maintainability]
draft: true
---

AI Agent 可以快速寫出程式碼，但當開發速度增加，工程師需要確認的重點也從程式碼產量轉向實際交付成果。講者以自己在開發過程中的經驗為例，分享如何讓 Agent 從單次 Coding 任務，逐步進入具有規格、分工、驗收與人工核准的軟體工作流。[^conference]

其中一個案例是需求交給 Agent 後，對方很快回報已完成；實際操作時卻發現部分功能並未完成。這個落差也是整場演講討論的起點：Agent 的完成回報並不等同於驗收結果。

## 從 Prompt Coding 到工作流

講者將 AI 開發方式分成不同階段。初期可以透過 Prompt 產生程式碼並直接部署，但後續遇到問題時，往往得再次調整 Prompt、重新部署。接著引入 Spec-driven Development（SDD）、Skill 及既有 CI 流程，讓 Agent 按照規格與紀律執行工作。

當工作量增加，工程師不只要考慮單一 Agent 的開發能力，更需要管理多個 Agent 的協作、實際驗收及部署後的治理。程式碼與 PR 數量不再是講者關注的主要成果，他更重視最終交付及能證明需求已完成的內容。

## 規格先行：把操作影片轉成 Spec

講者以和 UI Designer 合作的經驗說明，需求不一定從文字文件開始。客戶或設計師可以先畫出想要的畫面，再錄製操作影片或製作簡報，讓工程端更容易理解預期的使用方式。

收到影片後，由工程端的 Agent 將畫面與操作需求整理成 Spec，再依規格開始開發。即使不是從零建立的專案，也可以從既有設計及交接資料重新整理規格。

![需求以畫面、錄影或簡報輸入，由 Agent 整理 Spec，開發與獨立驗收後由人員確認關鍵操作。](https://github.com/user-attachments/assets/3868ae3b-a47e-41d8-8654-0ea61aec74e6){: width="800" height="650" loading="lazy" }

## 讓另一個 Agent 負責驗收

同一個 Coding Agent 在既有 Session 中完成實作後，若又由它自己撰寫測試並驗收，講者認為容易受到既有記憶與實作思路影響。因此，他分享將驗收工作交給另一個獨立 Agent 的方法：驗收者只讀取 Spec，不讀取實作程式碼。

![開發與驗收 Agent 分別讀取同一規格，開發提供應用程式，驗收 Agent 不讀程式碼而以 E2E 操作核對預期畫面。](https://github.com/user-attachments/assets/4bf57cf5-bc9b-403f-bfe2-3f48a7632c23){: width="800" height="510" loading="lazy" }

演講特別強調實機測試與 End-to-End（E2E）測試。相較於只檢查 Unit Test 是否通過，他更關注使用者實際操作應用程式時，畫面與功能是否呈現預期效果。展示案例使用虛擬驗收角色開啟 App 並進行操作，以確認需求的最終呈現。

## 多 Agent 分工與即時工作狀態

講者展示透過 Agent 協作進行較複雜的需求規劃和任務分派，提到 Swarm 這類協作方式，並以工作流儀表板觀察任務狀態。

![儀表板分派任務至不同 Agent，各自開發並透過 Git Workflow 整合，呈現即時任務狀態。](https://github.com/user-attachments/assets/8ee92b9e-0302-4b20-a237-f50e0ea1e1b5){: width="800" height="590" loading="lazy" }

多個 Agent 若需要修改同一份 Codebase，就必須避免互相覆蓋或破壞彼此的成果，因此講者將 Git Workflow 納入分工與整合過程。展示案例也包含讓 Agent 進行調研、撰寫文章及自動發布。儀表板則用來查看各項工作的即時進度與異常。

## 將限制從 Prompt 移到工具與權限

講者分享曾經在 Prompt 中要求 Agent 不要直接部署到正式環境，仍發生未遵循要求的情況。他提出將特定操作抽離成獨立工具，再以 Skill 約束 Agent 的使用方式，而不是只靠自然語言禁止。

對於可能造成資料庫 Schema Breaking Change 的操作，以及涉及安全、資金或其他破壞性行為的工作，講者認為仍需由人員確認。了解系統風險、決定哪些操作需要核准，也是工程師在 Agent 工作流中的重要角色。

## 大腦與手腳分離：中央調度與憑證

講者以自己的助理工作流為例，說明如何將中央 Agent 當成接收需求及分派工作的「大腦」，實際執行工作則交給地端開發機或雲端 VM。這讓他離開電腦時也能透過通訊方式交代工作，而不必將所有 Credential 都交給中央 Agent。

![中央 Agent 負責調度，透過 MCP 限定可操作的路徑及工作，實際執行於地端或雲端，敏感憑證與高風險操作保留控制。](https://github.com/user-attachments/assets/2d3c1e01-7aa0-4719-b1c7-1ff95fad72ef){: width="800" height="630" loading="lazy" }

他分享透過自行開發的 MCP 介面，讓中央 Agent 僅能看到指定 Workspace、指定路徑及執行允許的操作，並將憑證和實際操作能力分開管理。

## 模型分工與 Prompt Cache

講者認為，需求探索或需要大量推理的任務可以使用較強的模型；自己已經熟悉、流程明確的工作，則不必每次都選最強的模型。可先使用快速、成本較低的方式討論需求，再視工作複雜度投入較高能力的模型。

![例行工作優先低成本模型，探索或重型任務需要時採用強模型；快取命中亦影響費用。](https://github.com/user-attachments/assets/ec3c0636-13f1-40e9-b68a-4312a43e9d62){: width="800" height="410" loading="lazy" }

談到長時間的 Agent Session，講者也提及 Context Window 與 Compact：上下文被壓縮後，重要的是需要時是否能重新找回先前資訊。他另外提醒，部分平台對重複的 Prompt 輸入提供 Cache 折扣，因此單純減少 Token 數量未必會降低總成本；重新整理輸入可能使原本可使用的 Cache 失效。

## 工程師的角色：規格、驗收與關鍵決策

演講最後回到工程師在人機協作中的角色。當產出程式碼及執行工作的能力逐漸交給 Agent，工程師更需要像 PM 一樣理解需求、描述預期結果、分派工作並安排驗收。

講者歸納幾個重點：規格先行、獨立驗收，以及讓高風險操作保留人員核准。Agent 可以快速執行工作，但最後的成果仍要回到需求與實際使用效果來確認。

## 參考資料

[^conference]: [DevFest Taipei 2026 官方議程](https://devfest-taipei.gdg.tw/2026/) — GDG Taipei

1. 引用資料由系統自動產生
{:footnotes}

## 更新紀錄

| 日期 | 更新內容 |
| --- | --- |
| 2026-12-16 | 審閱草稿：聚焦演講內容，未發布 |
{: .update-history}
