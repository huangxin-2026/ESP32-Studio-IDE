ESP32 AI 工作室（Windows）
1. 安裝 Python 3（python.org），使用 USB 資料線連接已安裝 MicroPython 的 ESP32。
2. 撤銷已公開的 API key，建立新的 key。雙擊 start.bat，輸入新金鑰（不儲存至檔案）。
3. Chrome 或 Edge 開啟 http://127.0.0.1:8765，允許麥克風或輸入文字。
4. 輸入需求與實際 GPIO，生成程式，檢查後選擇 COM 埠並寫入。執行按鈕會執行 ai_program.py。
5. 不會自動覆蓋 main.py，也不會安裝 MicroPython 韌體或 OLED 等額外函式庫。
6. API 按使用量收費；語音辨識可能需要網路及瀏覽器語音服務。
7. 執行持續迴圈時可能逾時，請觀察板上輸出，必要時按 EN 重啟。
8. 若 COM 埠找不到，確認資料線、USB 驅動、關閉 Thonny。
