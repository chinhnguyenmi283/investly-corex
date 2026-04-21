from nicegui import ui, app
from components.menu import menu
from services.fin_gpt import generate_response

@ui.page('/chat')
def chat_page():
    """Trang AI Chat."""
    menu(current_path='/chat')

    # Lưu trữ lịch sử chat trong session của người dùng
    if 'chat_history' not in app.storage.user:
        # Khởi tạo với một "system prompt" để định hướng cho AI
        app.storage.user['chat_history'] = [
            {"role": "system", "content": "You are a helpful financial assistant for the Vietnamese stock market. Be concise and clear."}
        ]

    async def send_message():
        """Hàm xử lý gửi tin nhắn và nhận phản hồi từ AI."""
        user_message = text_input.value
        if not user_message:
            return

        # Xóa ô nhập và vô hiệu hóa trong khi chờ phản hồi
        text_input.value = ''
        text_input.disable()
        send_button.disable()

        # Hiển thị tin nhắn của người dùng
        with message_container:
            with ui.row().classes('w-full justify-end mb-2 pr-2'):
                ui.label(user_message).classes('bg-[#007AFF] text-white px-5 py-2.5 rounded-[20px] rounded-br-sm max-w-[75%] break-words shadow-sm text-[15px] leading-relaxed tracking-wide')

        # Hiển thị chỉ báo "đang gõ..."
        with message_container:
            thinking_message_container = ui.row().classes('w-full justify-start mb-2 pl-2')
            with thinking_message_container:
                thinking_message = ui.column().classes('bg-[#E9E9EB] text-gray-900 px-5 py-2.5 rounded-[20px] rounded-bl-sm max-w-[85%] shadow-sm items-start')
                with thinking_message:
                    ui.spinner('dots', size='md', color='gray-500').classes('my-1')

        # Lấy phản hồi từ AI (chạy trong thread riêng để không block giao diện)
        import asyncio
        response_text = await asyncio.to_thread(
            generate_response, 
            user_message, 
            app.storage.user['chat_history']
        )
        
        # Xóa chỉ báo và hiển thị phản hồi thực tế
        thinking_message.clear()
        with thinking_message:
            ui.markdown(response_text).classes('text-[15px] leading-relaxed text-gray-900 markdown-content break-words')

        # Kích hoạt lại ô nhập liệu
        text_input.enable()
        send_button.enable()
        text_input.focus()

    # --- Bố cục Giao diện ---
    with ui.column().classes('w-full items-center p-0'):
        with ui.column().classes('w-full py-6 px-4 items-center gap-1'):
            ui.avatar(icon='smart_toy', size='xl', color='white', text_color='blue-600').classes('mb-1 shadow-sm border border-gray-100')
            ui.label('AI Financial Assistant').classes('text-2xl font-semibold tracking-tight text-gray-900')
            ui.label('VnStock • Powered by Apple Design').classes('text-sm text-gray-500 font-medium')
        
        # Vùng chứa tin nhắn chat
        message_container = ui.column().classes('w-full max-w-3xl mx-auto h-[60vh] overflow-y-auto p-6 bg-white/70 backdrop-blur-xl border border-gray-100 rounded-[32px] shadow-sm mb-4')

    with ui.footer().classes('bg-white/80 backdrop-blur-xl border-t border-gray-200/50 p-4 pb-8 z-50'):
        with ui.row().classes('w-full max-w-3xl mx-auto items-center gap-3 px-2 rounded-full bg-[#F5F5F7] border border-gray-200/50 pr-2 pl-4 py-1 shadow-inner'):
            text_input = ui.input(placeholder='Ask AI...') \
                .props('borderless dense') \
                .classes('flex-grow text-[15px] bg-transparent') \
                .on('keydown.enter.prevent', send_message)
            
            send_button = ui.button(on_click=send_message).classes('rounded-full bg-[#007AFF] text-white h-8 w-8 min-h-[32px] min-w-[32px] p-0 shadow-sm transition-transform hover:scale-105').props('icon=arrow_upward un-elevated')