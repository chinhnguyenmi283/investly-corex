from nicegui import ui, app
from typing import Dict

def menu(current_path: str = '/'):
    """Tạo header và menu điều hướng chính."""
    # Khởi tạo Dark mode
    dark = ui.dark_mode(True)
    
    # Định nghĩa các mục menu và đường dẫn tương ứng
    # Trang chủ được đặt tại '/' theo file all_stocks.py
    menu_items: Dict[str, Dict[str, str]] = {
        'vn30': {'label': 'Home', 'path': '/', },
        'news': {'label': 'News & Community', 'path': '/news', },
        'chat': {'label': 'AI Chat', 'path': '/chat', },
        'trading': {'label': 'Trading & Chart', 'path': '/trading', },
        'finance': {'label': 'Finance', 'path': '/finance', },
    }

    # Làm header trong suốt để bọc một thanh menu floating ở giữa
    with ui.header(elevated=False).classes('bg-transparent z-50 mt-2 px-6 py-2'):
        with ui.row().classes('w-full items-center justify-between'):
            # Bên trái: Tên trang
            with ui.row().classes('flex-1 justify-start'):
                ui.label('Investly').classes('text-2xl font-bold tracking-tight text-gray-900 dark:text-white')
            
            # Ở giữa: Thanh menu floating
            with ui.row().classes('flex-none items-center bg-white/80 backdrop-blur-md border border-gray-200 text-gray-900 rounded-full shadow-sm dark:bg-[#1c1c1e]/90 dark:border-gray-800 dark:text-white transition-colors duration-300 px-2 py-1'):
                for item in menu_items.values():
                    # Kiểm tra xem mục menu có phải là trang hiện tại không
                    is_active = item['path'] == current_path
                    
                    # Nút không viết hoa (no-caps), không có viền nổi (flat)
                    button = ui.button(item['label'], on_click=lambda i=item: ui.navigate.to(i['path'])) \
                               .props('flat no-caps') \
                               .classes('px-4 py-2 rounded-full transition-all duration-300')
                    
                    # Cùng màu nền với menu (transparent), thêm !important để ghi đè class mặc định của nicegui
                    if is_active:
                        button.classes('bg-transparent !text-[#007AFF] font-bold dark:!text-[#0a84ff]')
                    else:
                        button.classes('bg-transparent !text-gray-700 font-medium hover:!text-[#007AFF] dark:!text-white dark:hover:!text-[#0a84ff]')
                
                ui.separator().props('vertical').classes('mx-2 opacity-50 dark:opacity-20 h-6')
                # Nút bật/tắt dark mode
                ui.button(on_click=dark.toggle).props('icon=dark_mode flat round').classes('!text-gray-700 dark:!text-white hover:!text-[#007AFF] dark:hover:!text-[#0a84ff] transition-colors')

            # Bên phải: Layout spacer để thanh menu luôn ở đúng giữa
            with ui.row().classes('flex-1 justify-end'):
                pass

if __name__ == '__main__':
    # Ví dụ để chạy và kiểm tra giao diện menu
    pass