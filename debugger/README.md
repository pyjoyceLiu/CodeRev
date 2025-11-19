# Debugging Assistant - 程式除錯輔助系統

這是一個為程式教學設計的除錯輔助系統，幫助學生分析程式錯誤並提供個人化補救教材。系統結合資料庫資料分析與 GPT 智慧回饋，提供精準的程式錯誤診斷與學習建議。

## 系統架構

此系統採用前後端分離架構：

- **前端**：使用 React 開發的互動介面
- **後端**：使用 Flask 開發的 API 服務
- **資料庫**：使用三個資料庫儲存不同類型的資料
  - `viscode` - 儲存學生程式碼與執行結果
  - `oj` - 儲存程式題目資訊
  - `debugging` - 儲存 GPT 回饋和補救教材

## 後端 (Backend)

### 核心檔案
- `app.py` - Flask 主應用入口
- `config.py` - 資料庫連接設定

### 資料庫模型
- `models/oj_models.py` - 管理程式題目資料
- `models/viscode_models.py` - 管理學生程式碼提交記錄
- `models/debugging_models.py` - 管理 GPT 回饋資料
- `models/recommendation_models.py` - 管理補救教材與錯誤統計
- `models/auth_models.py` - 管理學生認證資料

### API 路由
- `routes/problems.py` - 題目相關 API
- `routes/student_code.py` - 學生程式碼相關 API
- `routes/feedback.py` - GPT 回饋相關 API
- `routes/recommendation.py` - 補救教材生成 API
- `routes/auth.py` - 學生認證 API

## 前端 (Frontend)

### 核心檔案
- `src/App.js` - 應用程式入口與路由管理
- `src/config.js` - API 設定

### 主要頁面
- `src/pages/LoginPage.js` - 登入頁面
- `src/pages/MainPage.js` - 程式除錯主頁
- `src/pages/RecommendationPage.js` - 錯誤回顧與補救教材頁面

### 程式除錯功能 (Coding Help)
- `components/debugging/Sidebar.js` - 題目章節導航
- `components/debugging/ProblemView.js` - 題目顯示
- `components/debugging/CodeView.js` - 程式碼顯示
- `components/debugging/Feedback.js` - GPT 回饋顯示

### 錯誤回顧功能 (Error Review)
- `components/recommendation/Sidebar.js` - 週次選擇
- `components/recommendation/ConceptMap.js` - 概念掌握視覺化
- `components/recommendation/CodeAnalysis.js` - 錯誤程式分析
- `components/recommendation/Practice.js` - 互動式練習題
- `components/recommendation/ErrorStats.js` - 錯誤類型統計

## 系統功能

### 1. 程式除錯輔助
- 顯示學生的程式提交與執行結果
- 使用 GPT 分析程式錯誤並提供修正建議
- 允許學生評價 GPT 回饋的有效性

### 2. 個人化補救教材
- 按週次生成個人化的錯誤回顧
- 顯示程式概念掌握情況的視覺化圖表
- 提供針對性的程式錯誤練習題
- 即時評分與詳細解析

## 技術選用

- **前端**：React, Axios, React Markdown, React Syntax Highlighter
- **後端**：Flask, SQLAlchemy, OpenAI API
- **資料庫**：MySQL

## 安裝與執行

1. 設定資料庫連接參數 (config.py)
2. 安裝後端依賴：
   ```
   pip install -r requirements.txt
   ```
3. 啟動後端服務：
   ```
   python app.py
   ```
4. 安裝前端依賴：
   ```
   cd frontend
   npm install
   ```
5. 啟動前端服務：
   ```
   npm start
   ```

## 注意事項

系統需要連接三個資料庫，並且需要有效的 OpenAI API 金鑰才能使用 GPT 回饋功能。
