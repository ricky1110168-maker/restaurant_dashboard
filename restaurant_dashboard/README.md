# 暖食堂 Flask 點餐 Dashboard

## 功能
- HTML、CSS、JavaScript 前端 + Python Flask 後端
- 原始 8 種餐點與價格
- 購物車新增、修改數量、刪除、結帳
- SQLite 儲存訂單與明細
- Dashboard 顯示訂單數、累計營業額、菜單品項、購物車數量及最新訂單

## 本機啟動
1. 安裝 Python 3.10+
2. 在此資料夾開啟終端機
3. 執行 `python -m pip install -r requirements.txt`
4. 執行 `python app.py`
5. 瀏覽器開啟 http://127.0.0.1:5000

## 公開部署
部署前請設定隨機 `SECRET_KEY`，並使用正式 WSGI 伺服器；不要在正式環境使用 Flask debug 模式。本範例未串接線上金流。
