---
title: "DevFest Taipei 2026 - 博雅 202 - 裝了工具不等於自動化：用 Antigravity 打造「可驗證」的 AI 開發工作流"
date: 2026-12-16
last_modified_at: 2026-12-16
description: "整理 DevFest Taipei 2026 Antigravity 議程，透過九張圖解說明規格驅動開發、平行分工、獨立審查與交付證據，逐步建立可驗證的 AI 開發工作流。"
categories: [code]
tags: [code-review, maintainability]
---

議程日期 2026/12/13　｜　12:00–12:40（台北時間）　｜　講者 ATai[^devfest-agenda][^gdg-taipei-event]

AI 已經能快速產出程式碼，但產出不等於交付。當開發速度增加，如何確認需求、程式碼與測試結果是否可靠，反而成為更重要的工程問題。

這場議程從 CI/CD 的演進出發，分享如何組合 Antigravity 的 Agent 能力，逐步建立具備關卡、交付證據與獨立審查的開發工作流。本文整理議程觀念，並以圖解呈現適用於不同 AI Agent 工具的設計思路。

## 從 AI Coding 到 AI Workflow
{: #evolution}

<figure>
  <a href="https://github.com/user-attachments/assets/132baf8f-d82d-4ecf-8c03-8e97f427dff4">
    <img src="https://github.com/user-attachments/assets/132baf8f-d82d-4ecf-8c03-8e97f427dff4" alt="人工開發到 CI/CD 到 AI 工作流，瓶頸由撰寫轉為驗證" width="1320" height="385" loading="lazy">
  </a>
  <figcaption>圖 1｜自動化的演進與驗證瓶頸</figcaption>
</figure>

CI/CD 透過固定的建置、測試與部署程序降低人為錯誤。AI Agent 也需要類似的驗證條件，才能在增加產量的同時維持品質。自動化的核心，不是讓 AI 一次做完所有事情，而是讓每個階段都有可檢查的結果。

## 組合工具，而不是增加工具
{: #tools}

<figure>
  <a href="https://github.com/user-attachments/assets/dcfb4546-127c-42e3-854e-1d760c36f3ae">
    <img src="https://github.com/user-attachments/assets/dcfb4546-127c-42e3-854e-1d760c36f3ae" alt="Slash Command 與 Workflow 協調 Skill、Sub-Agent、MCP，Hook 作為驗證關卡" width="1320" height="570" loading="lazy">
  </a>
  <figcaption>圖 2｜五種能力如何組合（概念示意，不限定工具實作）</figcaption>
</figure>

Slash Command 用於明確啟動任務；Skill 封裝可重用的方法；MCP 連接外部資料與工具；Sub-Agent 分工並隔離上下文；Hook 則可在支援的生命週期事件中執行檢查或阻擋。各項能力應依實際工具支援與權限配置搭配使用。

<figure>
  <a href="https://github.com/user-attachments/assets/f0126f7e-0800-4ac5-b27b-870fef07b89d">
    <img src="https://github.com/user-attachments/assets/f0126f7e-0800-4ac5-b27b-870fef07b89d" alt="Rules、Skill、Spec、Workflow、Knowledge 五種資訊的責任分層" width="1320" height="508" loading="lazy">
  </a>
  <figcaption>圖 3｜以用途區分專案規範與知識</figcaption>
</figure>

在專案中，Rules、Skill 與 Spec 應各自承擔不同責任。為規則加上識別碼，也能讓 Reviewer 指出具體違反的項目；反覆修正的經驗則可轉化為 Knowledge，而不是留在一次性的對話中。

## 從規格走向可驗證的開發
{: #workflow}

<figure>
  <a href="https://github.com/user-attachments/assets/7cae34b8-f3f7-4297-b329-980f271a2b8e">
    <img src="https://github.com/user-attachments/assets/7cae34b8-f3f7-4297-b329-980f271a2b8e" alt="需求釐清、規格、拆任務、人工確認、自動化開發、品質審查、E2E 測試、證據、人工驗收與合併" width="1320" height="765" loading="lazy">
  </a>
  <figcaption>圖 4｜從需求到交付的工作流；失敗時應退回修正或暫停</figcaption>
</figure>

在實作之前，透過 AI 協助釐清需求、範圍與驗收情境，必要時建立 Prototype 確認預期成果。規格驅動開發（SDD）讓需求與實作保持一致；測試驅動開發（TDD）則可從失敗測試開始，逐步驗證程式邏輯。

<figure>
  <a href="https://github.com/user-attachments/assets/0eede352-2c4c-41f0-b2d2-9a22ce7879ed">
    <img src="https://github.com/user-attachments/assets/0eede352-2c4c-41f0-b2d2-9a22ce7879ed" alt="相同四個技術層級，水平切分逐層完成，垂直切分依功能跨層驗證" width="1320" height="544" loading="lazy">
  </a>
  <figcaption>圖 5｜垂直切分有助於較早驗證完整功能</figcaption>
</figure>

垂直拆分以使用者功能為單位，讓每片功能能跨越介面、API 與資料層得到驗證。但共享元件或資料結構仍可能存在依賴，因此應先辨識前置條件，不能假設所有任務都能同時執行。

<figure>
  <a href="https://github.com/user-attachments/assets/edff828e-6bfe-4d5a-81a1-8da03f18f365">
    <img src="https://github.com/user-attachments/assets/edff828e-6bfe-4d5a-81a1-8da03f18f365" alt="API Contract 是前端與後端 Agent 的共同前置條件，完成後經整合和 E2E 測試" width="1320" height="450" loading="lazy">
  </a>
  <figcaption>圖 6｜先建立共同契約，再進行平行開發</figcaption>
</figure>

例如前後端分離的專案，先定義 API Contract，前端使用 Mock，後端依契約實作並測試，最後進行整合驗證。如果契約需要變更，應同步受影響的任務。

## 將品質要求轉化為可執行的關卡
{: #quality}

<figure>
  <a href="https://github.com/user-attachments/assets/b5cf3598-6583-40ca-9649-397492a8c959">
    <img src="https://github.com/user-attachments/assets/b5cf3598-6583-40ca-9649-397492a8c959" alt="Coding Agent 經固定驗證工具與唯讀 Reviewer，交付證據並以 PASS FAIL BLOCKED 分流" width="1320" height="485" loading="lazy">
  </a>
  <figcaption>圖 7｜獨立審查與一致的驗證狀態</figcaption>
</figure>

能由固定工具判斷的條件，例如 Build、Test、Lint，適合優先由 Hook 或 CI/CD 執行；需要理解規格或設計取捨的內容，再交由獨立 Reviewer 判斷。Reviewer 應從實際 Git Diff 與原始規格取得資訊，並可依需要採用唯讀權限、獨立上下文或不同模型。獨立審查仍不能保證結果正確，必須搭配測試與其他驗證。

對於交接結果，可區分 PASS、FAIL、BLOCKED。通過才能往下執行，失敗退回修正，缺少權限、資訊或其他前置條件時則暫停。

**Evidence：完成任務需要留下什麼？**

- Build、Unit Test、Integration Test 結果
- Rules 與 Spec 的審查報告
- 使用者操作情境的 E2E 紀錄、截圖或錄影
- 變更影響範圍、限制與未完成的驗證

單元測試通過，只能證明已定義的測試條件得到滿足。使用者情境仍可透過瀏覽器操作等方式驗證，讓人類在最終驗收時有具體證據可檢查。

## 將反覆修正轉化為長期改善
{: #knowledge}

<figure>
  <a href="https://github.com/user-attachments/assets/9f81790a-2a70-4f7f-8530-1e85932f2d00">
    <img src="https://github.com/user-attachments/assets/9f81790a-2a70-4f7f-8530-1e85932f2d00" alt="發現問題、分析原因、改善機制、再次驗證形成循環" width="1320" height="435" loading="lazy">
  </a>
  <figcaption>圖 8｜將單次修正轉化為長期改善</figcaption>
</figure>

重複出現的架構問題可以更新 Rules；固定操作可整理為 Skill；能機械判斷的錯誤可以加入 Hook 或 Quality Gate；設計背景則保存於 Knowledge。由 AI 產生的更新也需要適當審查，避免錯誤判斷變成長期規範。

## 逐步提高自主程度
{: #autonomy}

<figure>
  <a href="https://github.com/user-attachments/assets/90002888-24e0-4c1f-ae56-bc0592d56736">
    <img src="https://github.com/user-attachments/assets/90002888-24e0-4c1f-ae56-bc0592d56736" alt="成熟度由人類監督、人工檢查證據、自動派工到符合條件自動交付" width="1320" height="445" loading="lazy">
  </a>
  <figcaption>圖 9｜自主權限的四個階段；階梯僅表示順序</figcaption>
</figure>

從最耗時或最容易出錯的步驟開始，把人工檢查轉化為可重複的驗證程序。經過多次驗證後，再逐步擴大 AI 自主派工或交付的範圍。高風險操作及例外情境仍應保留人類決策權。

## 結語
{: #conclusion}

導入 Agent 的真正價值，在於建立一致且可重複的工程流程。當需求、分工、驗證與證據能彼此銜接，團隊才有基礎逐步提高自主程度。

> 產量能否持續擴大，取決於驗證機制是否足以支撐。

## 參考資料
{: #references}

[^devfest-agenda]: [DevFest Taipei 2026 官方議程](https://devfest-taipei.gdg.tw/2026/) — ATai，2026-12-13，博雅 202。
[^gdg-taipei-event]: [GDG Taipei 活動頁面](https://gdg.community.dev/events/details/google-gdg-taipei-presents-devfest-taipei-2026/)

1. 引用資料由系統自動產生
{:footnotes}

本文是議程觀念整理與工程實務延伸，非演講逐字稿；所有圖解由本文重新繪製，非講者投影片。

## 更新紀錄
{: #updates}

| 日期 | 更新內容 |
| --- | --- |
| 2026-12-16 | 初版發布 |
{: .update-history}
