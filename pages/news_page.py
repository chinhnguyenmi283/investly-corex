import asyncio
import os
from nicegui import ui, app
from components.menu import menu
from services.news_scraper import get_news_for_stock, save_f319_discussions_to_file
from services.sentiment_analyzer import analyze_discussions_sentiment, analyze_sentiment_and_summarize
from pages.all_stocks import STOCK_LIST

# Lấy danh sách mã cổ phiếu mặc định, cho phép nhập thêm mã khác
STOCK_SYMBOLS = sorted(STOCK_LIST)

@ui.page('/news')
def news_page():
    """Trang tổng hợp tin tức cổ phiếu."""
    menu(current_path='/news')

    # Biến trạng thái để lưu trữ lựa chọn của người dùng
    state = {'selected_stock': None}

    async def search_news():
        """Hàm xử lý sự kiện tìm kiếm tin tức."""
        if not state['selected_stock']:
            ui.notify('Please select a stock symbol.', type='warning')
            return

        # Xóa kết quả cũ và hiển thị spinner loading
        results_area.clear()
        with results_area:
            with ui.row().classes('w-full justify-center p-8'):
                ui.spinner(size='lg', color='blue')
                ui.label(f"Searching for news on {state['selected_stock']}...").classes('ml-4 text-lg text-gray-600 dark:text-gray-300')

        # Chạy tác vụ scraping trong một thread riêng để không block giao diện
        articles = await asyncio.to_thread(get_news_for_stock, state['selected_stock'])
        
        # Cập nhật giao diện với kết quả
        update_results(articles)

    async def download_f319():
        """Hàm xử lý cào và tải file thảo luận F319."""
        if not state['selected_stock']:
            ui.notify('Please select a stock symbol.', type='warning')
            return

        ui.notify(f"Aggregating F319 discussions for {state['selected_stock']}...", type='info')
        
        # Chạy tác vụ scraping tạo file trong một thread riêng
        filename = await asyncio.to_thread(save_f319_discussions_to_file, state['selected_stock'])
        
        # Tự động đẩy file về trình duyệt của người dùng để tải xuống
        if filename and os.path.exists(filename):
            ui.download(filename)
            ui.notify('File downloaded successfully!', type='positive')
        else:
            ui.notify('No discussions found or an error occurred.', type='negative')

    async def analyze_f319_sentiment():
        """Hàm xử lý phân tích cảm xúc từ thảo luận F319."""
        if not state['selected_stock']:
            ui.notify('Please select a stock symbol.', type='warning')
            return

        # Xóa kết quả cũ và hiển thị spinner
        results_area.clear()
        with results_area:
            with ui.row().classes('w-full justify-center p-8'):
                ui.spinner(size='lg', color='deep-orange')
                ui.label(f"Analyzing F319 sentiment for {state['selected_stock']}...").classes('ml-4 text-lg text-gray-600 dark:text-gray-300')
            ui.label("This AI processing may take a few minutes. Please wait...").classes('w-full text-center text-sm text-gray-500 dark:text-gray-400')

        # 1. Tạo file thảo luận
        filename = await asyncio.to_thread(save_f319_discussions_to_file, state['selected_stock'])
        
        if not filename or not os.path.exists(filename):
            results_area.clear()
            with results_area:
                ui.notify('Không tìm thấy bài thảo luận hoặc có lỗi xảy ra khi tạo file.', type='negative')
            return

        # 2. Phân tích cảm xúc từ file
        analysis_result = await asyncio.to_thread(analyze_discussions_sentiment, filename)

        # 3. Hiển thị kết quả
        results_area.clear()
        with results_area:
            if "error" in analysis_result or analysis_result.get("total_comments_analyzed", 0) == 0:
                error_msg = analysis_result.get("error", f"Not enough data to analyze for {state['selected_stock']}.")
                ui.label(f"Error: {error_msg}").classes('text-negative text-center w-full')
                return

            ui.label(f"F319 Sentiment Analysis for {state['selected_stock']}").classes('text-2xl font-semibold tracking-tight mb-6 text-center text-gray-900 dark:text-gray-100')
            
            with ui.card().classes('w-full p-8 bg-white/80 dark:bg-gray-900/80 backdrop-blur-xl rounded-3xl shadow-sm border border-gray-100 dark:border-gray-800'):
                ui.label('Overall Sentiment').classes('text-lg font-semibold text-gray-900 dark:text-gray-100 mb-2')
                sentiment_color = {"Tích cực": "text-green-600 bg-green-50 dark:text-green-400 dark:bg-green-900/30", "Tiêu cực": "text-red-600 bg-red-50 dark:text-red-400 dark:bg-red-900/30", "Trung tính": "text-gray-600 bg-gray-50 dark:text-gray-400 dark:bg-gray-800/50"}.get(analysis_result.get("overall_sentiment"), "text-gray-900 bg-gray-100 dark:text-gray-100 dark:bg-gray-800")
                
                with ui.row().classes('items-center gap-4'):
                    ui.label(f'{analysis_result.get("overall_sentiment", "N/A")}').classes(f'font-bold {sentiment_color} px-4 py-2 rounded-xl text-lg')
                    ui.label(f'Based on {analysis_result.get("total_comments_analyzed", 0)} recent comments').classes('text-gray-500 dark:text-gray-400 font-medium')

                ui.separator().classes('my-6 opacity-30')
                
                ui.label('Sentiment Breakdown').classes('text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4')
                details = analysis_result.get("details", {})
                with ui.row().classes('gap-4 w-full justify-between sm:justify-start'):
                    with ui.column().classes('items-center p-4 bg-green-50/50 dark:bg-green-900/20 border border-green-100 dark:border-green-800/50 rounded-2xl flex-1 text-center'):
                        ui.label('Positive').classes('text-green-700 dark:text-green-400 font-medium mb-1')
                        ui.label(f"{details.get('Tích cực', 0)}").classes('text-3xl font-bold text-green-600 dark:text-green-400')
                    with ui.column().classes('items-center p-4 bg-red-50/50 dark:bg-red-900/20 border border-red-100 dark:border-red-800/50 rounded-2xl flex-1 text-center'):
                        ui.label('Negative').classes('text-red-700 dark:text-red-400 font-medium mb-1')
                        ui.label(f"{details.get('Tiêu cực', 0)}").classes('text-3xl font-bold text-red-600 dark:text-red-400')
                    with ui.column().classes('items-center p-4 bg-gray-50/50 dark:bg-gray-800/50 border border-gray-200 dark:border-gray-700 rounded-2xl flex-1 text-center'):
                        ui.label('Neutral').classes('text-gray-600 dark:text-gray-400 font-medium mb-1')
                        ui.label(f"{details.get('Trung tính', 0)}").classes('text-3xl font-bold text-gray-500 dark:text-gray-400')
                
                ui.separator().classes('my-6 opacity-30')
                ui.label('Key Highlights').classes('text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4')
                
                summaries = analysis_result.get("summaries", {})
                
                with ui.grid(columns=3).classes('w-full gap-6'):
                    # Cột Tích cực
                    with ui.column().classes('bg-green-50/30 dark:bg-green-900/10 p-4 rounded-2xl'):
                        with ui.row().classes('items-center gap-2 mb-3'):
                            ui.icon('trending_up', color='green-600').classes('dark:text-green-400')
                            ui.label('Strengths').classes('font-semibold text-green-700 dark:text-green-400')
                        if summaries.get("Tích cực"):
                            for summary in summaries["Tích cực"]:
                                ui.label(f"• {summary}").classes('ml-2 text-gray-700 dark:text-gray-300 text-sm mb-2 leading-relaxed')
                        else:
                            ui.label('No info available.').classes('text-gray-400 dark:text-gray-500 text-sm')
                    
                    # Cột Tiêu cực
                    with ui.column().classes('bg-red-50/30 dark:bg-red-900/10 p-4 rounded-2xl'):
                        with ui.row().classes('items-center gap-2 mb-3'):
                            ui.icon('trending_down', color='red-600').classes('dark:text-red-400')
                            ui.label('Risks').classes('font-semibold text-red-700 dark:text-red-400')
                        if summaries.get("Tiêu cực"):
                            for summary in summaries["Tiêu cực"]:
                                ui.label(f"• {summary}").classes('ml-2 text-gray-700 dark:text-gray-300 text-sm mb-2 leading-relaxed')
                        else:
                            ui.label('No info available.').classes('text-gray-400 dark:text-gray-500 text-sm')

                    # Cột Trung tính
                    with ui.column().classes('bg-gray-50/50 dark:bg-gray-800/30 p-4 rounded-2xl'):
                        with ui.row().classes('items-center gap-2 mb-3'):
                            ui.icon('info_outline', color='gray-500').classes('dark:text-gray-400')
                            ui.label('General Info').classes('font-semibold text-gray-600 dark:text-gray-300')
                        if summaries.get("Trung tính"):
                            for summary in summaries["Trung tính"]:
                                ui.label(f"• {summary}").classes('ml-2 text-gray-700 dark:text-gray-300 text-sm mb-2 leading-relaxed')
                        else:
                            ui.label('No info available.').classes('text-gray-400 dark:text-gray-500 text-sm')

    def update_results(articles: list):
        """Hàm hiển thị kết quả tin tức lên giao diện."""
        results_area.clear()
        with results_area:
            if not articles:
                ui.label('No news found.').classes('text-center w-full text-gray-500 dark:text-gray-400 p-4')
                return

            ui.label(f"Results for {state['selected_stock']}").classes('text-2xl font-semibold tracking-tight mb-6 text-gray-900 dark:text-gray-100')
            for article in articles:
                with ui.card().classes('w-full bg-white dark:bg-gray-900 rounded-3xl p-6 shadow-[0_2px_10px_rgb(0,0,0,0.03)] dark:shadow-[0_2px_10px_rgb(255,255,255,0.02)] border border-gray-100 dark:border-gray-800 hover:shadow-[0_8px_30px_rgb(0,0,0,0.08)] dark:hover:shadow-[0_8px_30px_rgb(255,255,255,0.05)] transition-all duration-300 gap-3 mb-4'):
                    ui.label(article.title).classes('text-xl font-semibold tracking-tight text-gray-900 dark:text-gray-500 leading-tight')
                    ui.link('Read original article →', target=article.link, new_tab=True).classes('text-[#007AFF] dark:text-blue-400 text-sm font-medium hover:underline')
                    ui.label(article.summary).classes('text-gray-600 dark:text-gray-400 leading-relaxed mt-2')
                    with ui.row().classes('w-full text-sm text-gray-400 dark:text-gray-500 mt-2 font-medium gap-6'):
                        with ui.row().classes('items-center gap-1'):
                            ui.icon('public', size='xs')
                            ui.label(article.source)
                        with ui.row().classes('items-center gap-1'):
                            ui.icon('schedule', size='xs')
                            ui.label(article.published_date)

    # --- Bố cục Giao diện ---
    with ui.column().classes('w-full items-center py-10 px-4 gap-6'):
        with ui.column().classes('items-center gap-2 text-center'):
            # ui.icon('newspaper', size='4xl').classes('text-gray-400 dark:text-gray-500')
            ui.label('News & Discussions').classes('text-3xl font-semibold tracking-tight text-gray-900 dark:text-gray-100')
            ui.label('Search market news and analyze community sentiment').classes('text-gray-500 dark:text-gray-400 font-medium')
            
        with ui.row().classes('items-center justify-center gap-3 p-2 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-full shadow-sm border border-gray-200 dark:border-gray-800 mt-4'):
            # Form tìm kiếm dạng capsule
            ui.select(options=STOCK_SYMBOLS, label='Symbol', with_input=True, new_value_mode='add-unique', on_change=lambda e: state.update({'selected_stock': e.value})).classes('w-32 ml-4').props('rounded outlined dense borderless uppercase')
            
            ui.button('Search', on_click=search_news).classes('rounded-full px-5 py-2 bg-[#007AFF] dark:bg-blue-600 text-white shadow-sm transition-all').props('icon=search flat no-caps')
            ui.button('Download F319', on_click=download_f319).classes('rounded-full px-4 py-2 bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700 transition-all').props('icon=file_download flat no-caps')
            ui.button('AI Analysis', on_click=analyze_f319_sentiment).classes('rounded-full px-5 py-2 mr-2 bg-purple-50 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 hover:bg-purple-100 dark:hover:bg-purple-800/50 border border-purple-200 dark:border-purple-800/50 transition-all').props('icon=psychology flat auto-close no-caps')
            
        results_area = ui.column().classes('w-full max-w-4xl mt-6 gap-4')