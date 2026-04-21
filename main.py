import os
import sys

# Thêm đường dẫn thư mục gốc vào `sys.path` để Python nhận diện các module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from nicegui import app, ui
from pages.all_stocks import all_stocks_page
from pages.news_page import news_page
from pages.chat_page import chat_page
from pages.trading_page import trading_page
from pages.finance_page import finance_page

# Cấu hình phong cách Apple (Apple Design Language) toàn cục
ui.add_head_html('''
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    body {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
        -webkit-font-smoothing: antialiased;
        transition: background-color 0.3s, color 0.3s;
    }
    body.body--light {
        background-color: #F5F5F7 !important;
        color: #1d1d1f !important;
    }
    body.body--dark {
        background-color: #000000 !important;
        color: #F5F5F7 !important;
    }
</style>
''')

# Sử dụng app.storage để lưu trạng thái dark mode
ui.run(storage_secret='vnstock_secret_key')