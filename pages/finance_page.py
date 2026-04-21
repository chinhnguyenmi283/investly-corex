import pandas as pd
from nicegui import ui
from components.menu import menu
from vnstock import Company

@ui.page('/finance')
def finance_page():
    menu(current_path='/finance')
    
    state = {'symbol': ''}
    
    async def load_finance():
        content_space.clear()
        symbol = state['symbol'].upper()
        if not symbol: return
        
        with content_space:
            with ui.row().classes('w-full h-64 items-center justify-center'):
                ui.spinner('dots', size='xl', color='blue')
                
        try:
            # Lấy data
            c = Company(symbol=symbol)
            # Use overview
            df = c.overview()
            
            # Khởi tạo lại không gian
            content_space.clear()
            
            if not df.empty:
                # Hiển thị dạng KPI cards
                info = df.iloc[0]
                
                with content_space:
                    with ui.grid(columns=4).classes('w-full gap-4'):
                        # Cột 1
                        with ui.card().classes('col-span-1 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-3xl p-6 shadow-sm border border-gray-100 dark:border-gray-800 transition-all hover:shadow-lg'):
                            ui.label('Ngành nghề').classes('text-sm text-gray-500 font-medium')
                            ui.label(info.get('industry', 'N/A')).classes('text-xl font-bold dark:text-gray-100 mt-2 line-clamp-2')
                        
                        # Cột 2
                        with ui.card().classes('col-span-1 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-3xl p-6 shadow-sm border border-gray-100 dark:border-gray-800 transition-all hover:shadow-lg'):
                            ui.label('P/E (Thu nhập)').classes('text-sm text-gray-500 font-medium')
                            ui.label(f"{info.get('pe', 'N/A')}").classes('text-4xl font-bold text-[#007AFF] mt-1')
                            
                        # Cột 3
                        with ui.card().classes('col-span-1 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-3xl p-6 shadow-sm border border-gray-100 dark:border-gray-800 transition-all hover:shadow-lg'):
                            ui.label('P/B (Sổ sách)').classes('text-sm text-gray-500 font-medium')
                            ui.label(f"{info.get('pb', 'N/A')}").classes('text-4xl font-bold text-purple-600 mt-1')
                            
                        # Cột 4
                        with ui.card().classes('col-span-1 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-3xl p-6 shadow-sm border border-gray-100 dark:border-gray-800 transition-all hover:shadow-lg'):
                            ui.label('Vốn hóa (Tỷ VNĐ)').classes('text-sm text-gray-500 font-medium')
                            market_cap = info.get('marketcap', 0)
                            ui.label(f"{market_cap:,}").classes('text-4xl font-bold text-green-600 mt-1')

                    # Bảng dữ liệu thêm
                    with ui.card().classes('w-full mt-6 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-3xl p-8 shadow-sm border border-gray-100 dark:border-gray-800'):
                        ui.label('Tổng quan Các chỉ số').classes('text-2xl font-semibold mb-4 dark:text-gray-100 tracking-tight')
                        ui.separator().classes('mb-4 opacity-50 dark:opacity-20')
                        # Convert dict attributes to strings for ui.grid
                        with ui.grid(columns=2).classes('w-full gap-x-12 gap-y-4'):
                            for col in df.columns:
                                val = df.iloc[0][col]
                                with ui.row().classes('justify-between border-b border-gray-100 dark:border-gray-800 pb-2 w-full'):
                                    ui.label(col).classes('text-gray-500 font-medium capitalize')
                                    ui.label(str(val)).classes('font-semibold dark:text-gray-200 text-right')
            else:
                with content_space:
                    ui.label('Không có dữ liệu phân tích hiện tại.').classes('m-auto text-gray-500')
                    
        except Exception as e:
            content_space.clear()
            with content_space:
                ui.label(f'Lỗi tải dữ liệu: {str(e)}').classes('text-red-500 m-auto')

    with ui.column().classes('w-full items-center py-10 px-4 gap-6'):
        with ui.row().classes('items-center justify-between w-full max-w-6xl'):
            ui.label('Phân tích Cơ bản Doanh nghiệp').classes('text-3xl font-semibold tracking-tight text-gray-900 dark:text-gray-100')
            
            with ui.row().classes('items-center gap-3 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-full shadow-sm border border-gray-200 dark:border-gray-800 p-2'):
                ui.input(placeholder='Mã CP (vd: MBB)', value=state['symbol'], on_change=lambda e: state.update({'symbol': e.value})).props('rounded outlined dense borderless').classes('w-32 ml-4 dark:text-white').on('keydown.enter', load_finance)
                ui.button('Truy xuất', on_click=load_finance).classes('rounded-full px-6 py-2 bg-[#007AFF] text-white shadow-sm').props('icon=psychology flat')
        
        # Vùng chứa
        content_space = ui.column().classes('w-full max-w-6xl')
        ui.timer(0.2, load_finance, once=True) # Load lần đầu
