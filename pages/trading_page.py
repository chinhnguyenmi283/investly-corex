import pandas as pd
from nicegui import ui
from components.menu import menu
from vnstock import Quote
from datetime import datetime, timedelta

@ui.page('/trading')
def trading_page():
    menu(current_path='/trading')
    
    state = {'symbol': 'FPT', 'days': 90}
    
    async def load_chart():
        chart_space.clear()
        symbol = state['symbol'].upper()
        if not symbol: return
        
        with chart_space:
            with ui.row().classes('w-full h-full items-center justify-center'):
                ui.spinner('dots', size='xl', color='blue')
                
        # Fake delay to allow UI to render spinner, run fetching blocking
        try:
            end_date = datetime.today().strftime('%Y-%m-%d')
            start_date = (datetime.today() - timedelta(days=state['days'])).strftime('%Y-%m-%d')
            
            quote = Quote(symbol=symbol)
            df = quote.history(start=start_date, end=end_date, interval='1D')
            
            # Format data for echarts: [open, close, lowest, highest]
            if not df.empty:
                # Chú ý: Cột time đôi khi là datetime, cột khác là float
                df['time'] = pd.to_datetime(df['time'])
                categoryData = df['time'].dt.strftime('%Y-%m-%d').tolist()
                
                # Candlestick ECharts format [open, close, low, high]
                values = df[['open', 'close', 'low', 'high']].values.tolist()
                
                options = {
                    'backgroundColor': 'transparent',
                    'tooltip': { 'trigger': 'axis', 'axisPointer': { 'type': 'cross' } },
                    'xAxis': { 'type': 'category', 'data': categoryData, 'scale': True, 'boundaryGap': False, 'axisLine': {'onZero': False}, 'splitLine': {'show': False} },
                    'yAxis': { 'scale': True, 'splitArea': {'show': True} },
                    'dataZoom': [ {'type': 'inside', 'start': 0, 'end': 100}, {'show': True, 'type': 'slider', 'top': '90%', 'start': 0, 'end': 100} ],
                    'series': [
                        {
                            'name': symbol,
                            'type': 'candlestick',
                            'data': values,
                            'itemStyle': {
                                'color': '#14b143', # Xanh (VN)
                                'color0': '#ef232a', # Đỏ
                                'borderColor': '#14b143',
                                'borderColor0': '#ef232a'
                            }
                        }
                    ]
                }
                
                chart_space.clear()
                with chart_space:
                    ui.echart(options).classes('w-full h-full p-2')
            else:
                chart_space.clear()
                with chart_space:
                    ui.label('No Data available.').classes('m-auto text-gray-500')
                    
        except Exception as e:
            chart_space.clear()
            with chart_space:
                ui.label(f'Error loading chart: {str(e)}').classes('text-red-500 m-auto')

    with ui.column().classes('w-full items-center py-10 px-4 gap-6'):
        with ui.row().classes('items-center justify-between w-full max-w-6xl'):
            ui.label('Technical Analysis (Trading)').classes('text-3xl font-semibold tracking-tight text-gray-900 dark:text-gray-100')
            
            with ui.row().classes('items-center gap-3 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md rounded-full shadow-sm border border-gray-200 dark:border-gray-800 p-2'):
                ui.input(placeholder='Symbol (e.g. FPT)', value=state['symbol'], on_change=lambda e: state.update({'symbol': e.value})).props('rounded outlined dense borderless').classes('w-32 ml-4 dark:text-white')
                ui.select(options={30: '1 Month', 90: '3 Months', 180: '6 Months', 365: '1 Year'}, value=state['days'], on_change=lambda e: state.update({'days': e.value})).props('rounded outlined dense borderless').classes('w-32')
                ui.button('View', on_click=load_chart).classes('rounded-full px-6 py-2 bg-[#007AFF] text-white shadow-sm').props('icon=search flat')
        
        # Vùng chứa Chart dặt trong khung Apple Style
        with ui.card().classes('w-full max-w-6xl h-[70vh] bg-white/80 dark:bg-gray-900/60 backdrop-blur-md rounded-3xl shadow-[0_8px_30px_rgb(0,0,0,0.04)] border border-gray-100 dark:border-gray-800 p-4'):
            chart_space = ui.column().classes('w-full h-full flex flex-col justify-center')
            ui.timer(0.2, load_chart, once=True) # Load lần đầu
