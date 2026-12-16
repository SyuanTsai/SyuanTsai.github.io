---
title: DevFest Taipei 2026 - 博雅 302 - 當 API Gateway 遇上 MCP：讓企業既有 API 變成 AI Agent 的工具
date: '2026-12-16'
last_modified_at: '2026-12-16'
description: 從企業 API Gateway 與 MCP 的整合出發，整理 REST API 轉譯為 AI Agent 工具的架構、Google Cloud 示範與導入時的安全治理考量。
categories: [code]
tags: [api-gateway, mcp, ai-agent, google-cloud, devfest]
draft: false
---


**議程資訊：** 2026 年 12 月 13 日｜博雅 302｜13:40–14:20（台灣時間）｜Johnny Sung。[^agenda]

AI Agent 從回答問題走向執行任務後，最大的變化並不是模型是否更聰明，而是它開始需要存取企業的實際系統。例如查詢訂單、取得庫存，甚至執行出貨；這些能力往往早已存在於 REST API 中，卻不一定能讓 Agent 直接理解與使用。

在 DevFest Taipei 2026 的博雅 302 議程中，Johnny Sung 提出一個方向：如果企業已經有 API Gateway，是否能把 MCP 的協議轉譯放在 Gateway 層，而不是每個服務再開發一套 MCP Server？現場以 Google Cloud API Gateway、Cloud Run 與訂單系統示範這個概念。[^agenda]

## 從企業 API 到 Agent 的工具

傳統 Web 或 Mobile App 透過 API 存取後端服務，Gateway 可集中處理入口驗證、路由、流量管理與記錄。當多套服務直接相互呼叫時，呼叫路徑與治理方式可能變得難以掌握；Gateway 的價值之一，就是提供一致的入口。

Model Context Protocol（MCP）則為 AI 應用提供一致的外部工具介面。模型原有的知識無法保證包含最新的企業資料，Agent 可以透過工具查詢即時狀態，或者在取得許可的情況下要求系統執行動作。

## 為什麼不在每個服務前面再寫 MCP Server？

![上方為三套 MCP Server 各自串接訂單、金流及通知 API；下方由 API Gateway 集中轉譯並共用治理層。](https://github.com/user-attachments/assets/92da967d-b329-4e53-b393-6cefb87c74cb){: width="760" height="790" loading="lazy" }

獨立 MCP Server 是可行做法，但若訂單、金流與通知服務分屬不同團隊，一項共同的入口政策可能要在不同介面重新實作。講者的方案是把共通的協議轉譯集中在 API Gateway，保留現有 REST 服務，讓 Web、Mobile App 與 Agent 共用 API 基礎設施。

這不代表後端安全責任消失，也不代表所有 API 都應該開放給 Agent。集中化主要減少重複介面與入口治理的維護成本；需要跨 API 編排、複雜資料轉換或特殊協議的情境，仍可能需要獨立的工具服務。

## 利用 OpenAPI 把既有端點定義成 MCP Tool

![REST 訂單端點的 OpenAPI 3.x 定義經 API Gateway 轉譯為具有名稱、描述與輸入 Schema 的 MCP Tool。](https://github.com/user-attachments/assets/2a451b99-475b-48fc-af90-cbba88c42165){: width="760" height="715" loading="lazy" }

現場示範從 OpenAPI 3.x 文件出發，再加入 Google Cloud 的擴充欄位。Gateway 會依照 API operation 的資訊建立工具定義；具體的 description 與輸入 schema 能讓 Agent 判斷工具用途及應提供的參數。[^gcp-config]

以查詢單筆訂單為例，以下為依官方設定整理的局部示意，而非完整可直接部署的設定檔。只挑選合適的 operation 暴露，並保留實際後端、驗證與回應 schema 的設定。

```yaml
paths:
  /orders/{id}:
    get:
      operationId: getOrder
      summary: Get one order by its ID
      x-google-mcp-tool:
        name: get_order
        description: "Retrieve one order without modifying it."
```

若要一次開放符合條件的 operation，可以在文件層使用 `x-google-api-management.mcp: true`；若只想開放特定操作，則逐一設定 `x-google-mcp-tool`。全域啟用或設定工具列表驗證時，應注意其暴露範圍，明確排除不希望提供的 operation。[^gcp-config]

## 從 tools/list 到 tools/call：現場訂單系統示範

![MCP Client 初始化後探索工具，再送出 tools/call；Gateway 翻譯成 REST 請求並將 Cloud Run 的 HTTP 回應轉回 MCP 結果。](https://github.com/user-attachments/assets/c48e246b-4bae-44f0-aad9-d640bd512b27){: width="760" height="715" loading="lazy" }

講者先把訂單範例部署至 Cloud Run，再以 Google Cloud API Gateway 載入 OpenAPI 設定。範例包含兩種不同的操作：讀取訂單，以及執行確認出貨。接著以 AI 開發工具的遠端 MCP 設定連線至 Gateway，並展示 API Key 設定及 Gateway 的呼叫統計與記錄。

工具探索與實際執行是兩個不同階段。Client 初始化連線後呼叫 `tools/list` 取得工具清單與參數定義；確定要使用哪個工具時，再透過 `tools/call` 傳入參數。Gateway 將 MCP 的 JSON-RPC 請求轉換成後端能理解的 HTTP REST 請求，並將結果轉回 MCP 回應。[^gcp-overview]

透過瀏覽器直接開啟 MCP URL 並不等於完成有效的 MCP 呼叫。應使用相容 Client 驗證初始化、工具探索與呼叫，並確認必要的身分憑證及政策設定。

## 工程實務延伸：如何評估能否導入正式環境？

![AI Agent、Gateway 與後端分別負責互動決策、入口政策、資源授權與業務規則；可觀測性橫跨服務。](https://github.com/user-attachments/assets/5cb912f5-0186-4598-8910-67891de77766){: width="760" height="650" loading="lazy" }

Gateway 讓既有入口治理有機會被重用，但真正的風險在於 Agent 不只讀資料，也可能發起具副作用的操作。查詢訂單與確認出貨應有不同的授權範圍和稽核需求；對於不可逆或高影響操作，可加入執行前的人員確認及後端冪等性機制，避免重試造成重複出貨。

API Key 適合部分示範或應用程式識別情境，卻不能直接等同於終端使用者的資源授權。正式環境應評估可驗證的使用者身分、工具授權、後端資源權限以及日誌關聯，並避免將敏感參數、憑證或完整業務內容寫入記錄。Google Cloud 文件也特別提醒，工具探索預設沒有驗證，應依需求明確配置 `tools/list` 的安全設定。[^gcp-config]

截至 2026 年 12 月 16 日，Google Cloud API Gateway 的 MCP 功能仍標示為 Public Preview。官方列出 OpenAPI 3.x、HTTP 遠端呼叫等前提，並限制每個 Gateway 最多 1,000 個工具；stdio、Resources、Prompts 與長時間工具呼叫的 SSE 串流不在支援範圍內。這些限制會影響技術選型，正式導入前仍應重新核對版本與區域支援。[^gcp-overview][^gcp-limits]

建議以小範圍、唯讀的 API 做 PoC，驗證工具參數、未授權請求、錯誤轉譯、流量政策與記錄關聯，再逐步開放具修改能力的操作。這是延伸的工程驗證建議，並非現場示範已完成的企業級測試結果。

## 結語

這場演講的重要觀念，是把 MCP 視為企業 API 平台的新入口，而不是另一套需要全面重建的系統。如果 API 已經具有清楚的契約與治理機制，集中轉譯便可能減少導入 Agent 的重複工作；但能呼叫工具與被授權執行業務動作是兩件不同的事。能否在維持一致治理的前提下安全地開放既有能力，才是正式導入的關鍵。

## 參考資料

[^agenda]: [DevFest Taipei 2026 官方議程](https://devfest-taipei.gdg.tw/2026/) — GDG Taipei
[^gcp-config]: [Configure Model Context Protocol](https://docs.cloud.google.com/api-gateway/docs/mcp-configure) — Google Cloud
[^gcp-overview]: [Model Context Protocol overview](https://docs.cloud.google.com/api-gateway/docs/mcp-overview) — Google Cloud
[^gcp-limits]: [OpenAPI 3.x feature limitations](https://docs.cloud.google.com/api-gateway/docs/openapi-v3-limitations) — Google Cloud

1. 引用資料由系統自動產生
{:footnotes}

## 更新紀錄

| 日期 | 更新內容 |
| --- | --- |
| 2026-12-16 | 初版預覽（尚未發布） |
{: .update-history}
