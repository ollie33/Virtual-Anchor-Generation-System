# Token 使用量顯示功能更新

## 概述
已成功為虛擬財經主播系統添加了 token 使用量顯示功能，讓用戶能夠清楚看到每次 GPT 生成講稿時消耗的 token 數量。

## 修改的文件

### 1. main.py
- **位置**: 第763行
- **修改內容**: 在結果摘要中添加了 token 使用量顯示
- **代碼變更**:
  ```python
  print(f"Token 使用量: {script_result.get('tokens_used', 0)}")
  ```

### 2. quick_interactive.py
- **位置**: 第90行
- **修改內容**: 在互動式測試腳本中添加了 token 使用量顯示
- **代碼變更**:
  ```python
  print(f"Token 使用量: {script_result.get('tokens_used', 0)}")
  ```

### 3. test_gpt4o.py
- **位置**: 第64行
- **修改內容**: 在 GPT-4o 測試腳本中添加了 token 使用量顯示
- **代碼變更**:
  ```python
  print(f"Token 使用量: {script_result.get('tokens_used', 0)}")
  ```

### 4. test_system.py
- **位置**: 第323行
- **修改內容**: 在系統測試腳本中添加了 token 使用量顯示
- **代碼變更**:
  ```python
  print(f"🔢 Token 使用量: {script_result.get('tokens_used', 0)}")
  ```

## 功能說明

### Token 計數來源
Token 使用量來自 OpenAI API 的響應中的 `usage.total_tokens` 字段，該字段在 `generation/gpt_writer.py` 的第87行被正確捕獲：

```python
"tokens_used": response.usage.total_tokens,
```

### 顯示位置
Token 使用量會在以下情況顯示：
1. 主程式 (`main.py`) 的結果摘要中
2. 快速互動測試 (`quick_interactive.py`) 的結果中
3. GPT-4o 測試 (`test_gpt4o.py`) 的結果中
4. 系統測試 (`test_system.py`) 的結果中

### 顯示格式
- 主程式和互動測試：`Token 使用量: [數字]`
- 系統測試：`🔢 Token 使用量: [數字]`

## 使用方式

### 運行主程式
```bash
python main.py
```
在處理完成後，結果摘要會顯示 token 使用量。

### 運行互動測試
```bash
python quick_interactive.py
```
選擇模式1（只做分析）或模式2（完整流程），完成後會顯示 token 使用量。

### 運行 GPT-4o 測試
```bash
python test_gpt4o.py
```
測試完成後會顯示 token 使用量。

### 運行系統測試
```bash
python test_system.py
```
在生成模組測試部分會顯示 token 使用量。

## 注意事項

1. **API 金鑰要求**: 需要設置 `OPENAI_API_KEY` 環境變數才能使用 GPT 生成功能
2. **Token 計數準確性**: Token 計數來自 OpenAI 官方 API 響應，確保準確性
3. **向後兼容性**: 所有修改都保持了向後兼容性，不會影響現有功能
4. **錯誤處理**: 如果無法獲取 token 使用量，會顯示 0

## 測試建議

1. 設置 OpenAI API 金鑰
2. 運行 `python test_gpt4o.py` 進行快速測試
3. 檢查輸出中是否正確顯示 token 使用量
4. 運行完整流程測試以確保所有功能正常

## 總結

此次更新成功為系統添加了 token 使用量顯示功能，讓用戶能夠：
- 監控每次 GPT 調用的 token 消耗
- 更好地控制 API 使用成本
- 優化提示詞以減少 token 使用
- 追蹤系統的資源使用情況

所有修改都已完成並通過語法檢查，可以立即使用。


