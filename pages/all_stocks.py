import pandas as pd
import datetime
from nicegui import ui, app
from components.menu import menu
from nicegui_highcharts.events import ChartPointClickEventArguments
from vnstock import Quote, Listing
import asyncio
import concurrent.futures

# Danh sách các mã cổ phiếu được chọn lọc theo yêu cầu
_raw_stocks = ["VCB", "BID", "CTG", "TCB", "MBB", "ACB", "STB", "VIB", "VPB", "HDB", "LPB", "TPB", "MSB", "FPT", "MWG", "FRT", "MSN", "PNJ", "DGW", "VHM", "VIC", "VRE", "KDH", "NLG", "DXG", "PDR", "DIG", "NVL", "GVR", "KBC", "VGC", "HPG", "HSG", "NKG", "VNM", "SAB", "MSN", "DGC", "DCM", "DPM", "GAS", "POW", "REE", "VHC", "ANV", "SSI", "VND", "VCI", "HCM", "VIX", "GMD", "HAH", "PVT", "PLX", "BVH"]
# Lọc bỏ các mã trùng lặp (ví dụ MSN) nhưng vẫn giữ đúng trật tự
STOCK_LIST = list(dict.fromkeys(_raw_stocks))

# Mapper ngành sơ bộ cho danh sách cổ phiếu
SECTOR_MAP = {
    # Ngân hàng
    'VCB':'Ngân hàng', 'BID':'Ngân hàng', 'CTG':'Ngân hàng', 'TCB':'Ngân hàng', 'MBB':'Ngân hàng', 'ACB':'Ngân hàng', 'STB':'Ngân hàng', 'VIB':'Ngân hàng', 'VPB':'Ngân hàng', 'HDB':'Ngân hàng', 'LPB':'Ngân hàng', 'TPB':'Ngân hàng', 'MSB':'Ngân hàng', 'SHB':'Ngân hàng', 'SSB':'Ngân hàng',
    # Bán lẻ & Công nghệ
    'FPT':'Công nghệ', 'MWG':'Bán lẻ', 'FRT':'Bán lẻ', 'PNJ':'Bán lẻ', 'DGW':'Bán lẻ', 
    # Thực phẩm
    'VNM':'Thực phẩm', 'MSN':'Thực phẩm', 'SAB':'Thực phẩm',
    # Bất động sản & Xây dựng
    'VHM':'Bất động sản', 'VIC':'Bất động sản', 'VRE':'Bất động sản', 'KDH':'Bất động sản', 'NLG':'Bất động sản', 'DXG':'Bất động sản', 'PDR':'Bất động sản', 'DIG':'Bất động sản', 'NVL':'Bất động sản', 'KBC':'BĐS Khu công nghiệp', 'VGC':'BĐS Khu công nghiệp', 'BCM':'Xây dựng',
    # Hóa chất & Phân bón
    'GVR':'Hóa chất', 'DGC':'Hóa chất', 'DCM':'Phân bón', 'DPM':'Phân bón',
    # Thép
    'HPG':'Thép', 'HSG':'Thép', 'NKG':'Thép',
    # Năng lượng & Dầu khí
    'GAS':'Dầu khí', 'PLX':'Dầu khí', 'POW':'Điện', 'REE':'Điện',
    # Thủy sản
    'VHC':'Thủy sản', 'ANV':'Thủy sản',
    # Chứng khoán
    'SSI':'Chứng khoán', 'VND':'Chứng khoán', 'VCI':'Chứng khoán', 'HCM':'Chứng khoán', 'VIX':'Chứng khoán',
    # Cảng biển & Vận tải & Khác
    'GMD':'Vận tải biển', 'HAH':'Vận tải biển', 'PVT':'Vận tải biển', 'VJC':'Hàng Không', 'BVH':'Bảo hiểm'
}

def fetch_single_quote(symbol):
    try:
        q = Quote(symbol=symbol, source='VCI')
        end_date = datetime.date.today().strftime('%Y-%m-%d')
        start_date = (datetime.date.today() - datetime.timedelta(days=7)).strftime('%Y-%m-%d')
        h = q.history(start=start_date, end=end_date, interval='1D')
        if len(h) >= 2:
            latest = h.iloc[-1]
            prev = h.iloc[-2]
            pct_change = ((latest['close'] - prev['close']) / prev['close']) * 100
            return {
                'symbol': symbol,
                'open': latest['open'],
                'close': latest['close'],
                'volume': latest['volume'],
                'pct_change': round(pct_change, 2),
                'icb_name3': SECTOR_MAP.get(symbol, 'Khác')
            }
    except:
        pass
    return None

def fetch_market_data():
    """Kéo dữ liệu live cho toàn bộ danh sách sử dụng ThreadPool."""
    results = []
    # Tăng số lượng worker lên một chút vì danh sách HOSE (~400 mã) sẽ mất cấu trúc nếu dùng quá ít
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        futures = {executor.submit(fetch_single_quote, s): s for s in STOCK_LIST}
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            if res: results.append(res)
    return pd.DataFrame(results)

def fetch_market_indices():
    """Kéo VNINDEX và VN30 cho biểu đồ đường."""
    end_date = datetime.date.today().strftime('%Y-%m-%d')
    start_date = (datetime.date.today() - datetime.timedelta(days=30)).strftime('%Y-%m-%d')
    try:
        vi = Quote(symbol='VNINDEX', source='VCI').history(start=start_date, end=end_date, interval='1D')
        v30 = Quote(symbol='VN30', source='VCI').history(start=start_date, end=end_date, interval='1D')
        return vi, v30
    except:
        return pd.DataFrame(), pd.DataFrame()

# Biến render Treemap (Data tĩnh cho đến khi load xong)
df_stats_with_change = pd.DataFrame(columns=['symbol', 'close', 'open', 'volume', 'pct_change', 'icb_name3'])

@ui.page('/')
def all_stocks_page():
    menu(current_path='/')
    
    # ------------------ KHAY TRƯỢT CHI TIẾT ------------------
    detail_drawer = ui.right_drawer(fixed=False, value=False).classes('bg-white/80 dark:bg-gray-900/80 backdrop-blur-3xl border-l border-gray-200 dark:border-gray-800 p-6 shadow-2xl z-50').props('width=400 elevated overlay')
    
    with detail_drawer:
        with ui.row().classes('w-full justify-between items-center mb-6'):
            ui.label('Stock Details').classes('text-lg font-semibold tracking-tight text-gray-900 dark:text-gray-100')
            ui.button(on_click=detail_drawer.hide).props('icon=close flat round size=sm').classes('text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800 transition-colors')
        detail_content = ui.column().classes('w-full gap-4')

    # Hàm click treemap
    def handle_point_click(e: ChartPointClickEventArguments):
        stock_symbol = e.point_name
        if stock_symbol and not df_stats_with_change.empty:
            stock_info_df = df_stats_with_change[df_stats_with_change['symbol'] == stock_symbol]
            if not stock_info_df.empty:
                stock_info = stock_info_df.iloc[0]
                detail_content.clear()
                with detail_content:
                    with ui.row().classes('items-end gap-3 mb-1 w-full'):
                        ui.label(stock_info['symbol']).classes('text-5xl font-bold text-gray-900 dark:text-gray-100 tracking-tighter leading-none')
                        ui.label(stock_info['icb_name3']).classes('px-3 py-1 bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-300 rounded-full text-xs font-semibold uppercase tracking-wider mb-1 line-clamp-1')
                    
                    with ui.column().classes('gap-3 w-full p-4 bg-gray-50/50 dark:bg-gray-800/50 rounded-2xl border border-gray-100 dark:border-gray-700/50'):
                        ui.label(f"Change: {stock_info['pct_change']}%").classes(f"font-semibold text-xl {'text-green-600' if stock_info['pct_change']>0 else 'text-red-500'}")
                        ui.separator().classes('opacity-30 dark:opacity-20')
                        with ui.row().classes('justify-between w-full items-center'):
                            ui.label("Volume").classes('text-gray-500 dark:text-gray-400 font-medium')
                            ui.label(f"{stock_info['volume']:,}").classes('font-semibold text-gray-900 dark:text-gray-100 text-lg')
                        ui.separator().classes('opacity-30 dark:opacity-20')
                        with ui.row().classes('justify-between w-full items-center'):
                            ui.label("Open").classes('text-gray-500 dark:text-gray-400 font-medium')
                            ui.label(f"{stock_info['open']:,}").classes('font-semibold text-gray-900 dark:text-gray-100 text-lg')
                        ui.separator().classes('opacity-30 dark:opacity-20')
                        with ui.row().classes('justify-between w-full items-center'):
                            ui.label("Close / Current").classes('text-gray-500 dark:text-gray-400 font-medium')
                            ui.label(f"{stock_info['close']:,}").classes('font-semibold text-gray-900 dark:text-gray-100 text-lg')
                            
                    ui.button('View Candlestick Chart', on_click=lambda: ui.navigate.to('/trading')).classes('w-full rounded-2xl bg-[#007AFF] text-white py-3 shadow-sm font-medium transition-transform hover:scale-[1.02] mt-4').props('unelevated no-caps icon=candlestick_chart')
                detail_drawer.show()

    # ------------------ GIAO DIỆN CHÍNH ------------------
    with ui.column().classes('w-full items-center p-4 gap-6 relative'):
        
        # Loader che màn hình khi chưa có data
        loader_overlay = ui.column().classes('absolute z-50 inset-0 bg-white/70 dark:bg-black/70 backdrop-blur-md flex items-center justify-center h-[90vh] transition-opacity duration-300')
        with loader_overlay:
            ui.spinner('dots', size='xl', color='blue')
            ui.label('Syncing Live Market Data...').classes('text-gray-600 dark:text-gray-300 font-medium mt-4 text-lg')
        
        # Container chứa biểu đồ
        dashboard_content = ui.column().classes('w-full gap-6 opacity-0 transition-opacity duration-1000')
        
        with dashboard_content:
            # HÀNG 1: TREEMAP
            with ui.row().classes('w-full'):
                treemap_container = ui.card().classes('w-full h-[65vh] bg-transparent shadow-none border-none rounded-none p-2').props('flat')
            
            # HÀNG 2: BIỂU ĐỒ ĐƯỜNG KÉP & DONUT DÒNG TIỀN
            with ui.row().classes('w-full gap-4'):
                # LINE CHART VNINDEX
                line_card = ui.card().classes('flex-grow h-[500px] bg-transparent shadow-none border-none rounded-none p-4').props('flat')
                
                # BAR CHART TOP MOVERS (Scrollable do có tới 20 mã)
                movers_card = ui.card().classes('w-96 h-[500px] bg-transparent shadow-none border-none rounded-none p-4 overflow-y-auto').props('flat')
            
            with ui.row().classes('w-full justify-between items-center text-xs text-gray-400 font-medium px-4'):
                ui.label('Initial data powered by VNDIRECT / TCBS via vnstock3')
                reload_btn = ui.button('Refresh', icon='refresh').props('flat round size=sm').classes('text-gray-400')
    
    # ------------------ LOGIC TẢI DỮ LIỆU ASYNC ------------------
    async def load_live_data():
        loader_overlay.classes(remove='hidden', add='flex opacity-100')
        dashboard_content.classes(remove='opacity-100', add='opacity-0')
        
        # Gọi song song
        vi_df, v30_df = await asyncio.to_thread(fetch_market_indices)
        market_stats = await asyncio.to_thread(fetch_market_data)
        
        global df_stats_with_change
        df_stats_with_change = market_stats

        if not vi_df.empty:
            # Vẽ Line chart
            vi_df['time'] = pd.to_datetime(vi_df['time'])
            dates = vi_df['time'].dt.strftime('%m-%d').tolist()
            vi_data = vi_df['close'].tolist()
            # Mặc định v30_df bằng vi_df nếu không bóc được
            v30_data = v30_df['close'].tolist() if not v30_df.empty else vi_data
            
            line_opts = {
                'backgroundColor': 'transparent',
                'title': {'text': 'Market Indices (30 Days)', 'textStyle': {'color': '#666', 'fontSize': 16, 'fontWeight': 600}},
                'tooltip': {'trigger': 'axis'},
                'legend': {'data': ['VN-Index', 'VN30'], 'right': 10},
                'xAxis': {'type': 'category', 'data': dates, 'boundaryGap': False, 'splitLine': {'show': False}},
                'yAxis': {'type': 'value', 'scale': True, 'splitLine': {'lineStyle': {'color': 'rgba(128, 128, 128, 0.15)', 'type': 'dashed', 'width': 0.5}}},
                'series': [
                    {'name': 'VN-Index', 'type': 'line', 'data': vi_data, 'smooth': True, 'itemStyle': {'color': '#007AFF'}, 'areaStyle': {'opacity': 0.1, 'color': '#007AFF'}},
                    {'name': 'VN30', 'type': 'line', 'data': v30_data, 'smooth': True, 'itemStyle': {'color': '#FF9500'}}
                ]
            }
            line_card.clear()
            with line_card:
                ui.echart(line_opts).classes('w-full h-full object-contain')

        if not market_stats.empty:
            # VẼ TOP MOVERS
            movers = market_stats.sort_values(by='pct_change', ascending=False)
            top_gainers = movers.head(10)
            with movers_card:
                movers_card.clear()
                ui.label('🔥 Top 10 Gainers / Losers').classes('text-lg font-semibold tracking-tight text-gray-800 dark:text-gray-200 mb-2 sticky top-0 bg-transparent z-10 py-1 w-full backdrop-blur-3xl')
                for _, r in top_gainers.iterrows():
                    with ui.row().classes('w-full justify-between items-center py-2 border-b border-gray-100 dark:border-gray-800'):
                        with ui.row().classes('items-center gap-2'):
                            ui.label(r['symbol']).classes('font-bold text-gray-900 dark:text-gray-100')
                            ui.label(r['icb_name3']).classes('text-[10px] text-gray-500 bg-gray-100 dark:bg-gray-800 px-2 rounded-xl line-clamp-1 max-w-[80px]')
                        ui.label(f"+{r['pct_change']}%").classes('text-green-600 font-semibold')
                
                top_losers = movers.tail(10).sort_values(by='pct_change', ascending=True)
                for _, r in top_losers.iterrows():
                    with ui.row().classes('w-full justify-between items-center py-2 border-b border-gray-100 dark:border-gray-800 border-b-0'):
                        with ui.row().classes('items-center gap-2'):
                            ui.label(r['symbol']).classes('font-bold text-gray-900 dark:text-gray-100')
                            ui.label(r['icb_name3']).classes('text-[10px] text-gray-500 bg-gray-100 dark:bg-gray-800 px-2 rounded-xl line-clamp-1 max-w-[80px]')
                        ui.label(f"{r['pct_change']}%").classes('text-red-500 font-semibold')
        
            # Vẽ lại Treemap
            treemap_data_nodes = []
            industries = market_stats['icb_name3'].unique()
            for industry in industries:
                treemap_data_nodes.append({'id': industry, 'name': industry, 'isParent': True})
            for _, row in market_stats.iterrows():
                pct = row['pct_change']
                if pct >= 6.8: color = '#c000c0'      # Tím trần
                elif pct > 0: color = '#00b050'       # Xanh lá
                elif pct == 0: color = '#ffc000'      # Vàng tham chiếu
                elif pct > -6.8: color = '#ff0000'    # Đỏ
                else: color = '#00b0f0'               # Xanh lơ sàn
                
                # Độ lớn ô = khối lượng * giá (đại diện cho Giá trị giao dịch)
                trade_value = row['volume'] * row['close']
                
                treemap_data_nodes.append({
                    'parent': row['icb_name3'], 'name': row['symbol'], 'value': trade_value,
                    'volume': row['volume'], 'color': color, 'pct_change': row['pct_change']
                })
            
            current_time_str = datetime.datetime.now().strftime('%H:%M %m/%d/%Y')
            
            tm_config = {
                'chart': {'backgroundColor': 'transparent'}, # Nền trong suốt để hiện màu card bọc ngoài
                'title': {
                    'text': f'Market Status as of {current_time_str}',
                    'style': {'color': '#666666', 'fontSize': '14px', 'fontWeight': 'bold'}
                },
                'tooltip': {
                    'useHTML': True,
                    'pointFormat': '<b>{point.name}</b><br>Trading Value: <b>{point.value:,.0f}</b><br>Volume: <b>{point.volume:,.0f}</b><br>Change: <b>{point.pct_change}%</b>'
                },
                'credits': {'enabled': False},
                'series': [{
                    'type': 'treemap', 'name': 'VN30', 'allowTraversingTree': False, 'borderRadius': 0,
                    'layoutAlgorithm': 'squarified',
                    'levels': [
                        {'level': 1, 'layoutAlgorithm': 'squarified', 'groupPadding': 2, 'dataLabels': {'enabled': True, 'align': 'left', 'verticalAlign': 'top', 'style': {'fontSize': '12px', 'fontWeight': 'bold', 'color': '#999999', 'textOutline': 'none'}}, 'borderWidth': 1, 'borderColor': '#000000'},
                        {'level': 2, 'layoutAlgorithm': 'squarified', 'borderWidth': 1, 'borderColor': '#000000', 'dataLabels': {'useHTML': True, 'enabled': True, 'align': 'center', 'verticalAlign': 'middle', ':formatter': """function() { const fontSize = this.point.shapeArgs.width > 50 ? '15px' : '11px'; return `<div style="text-align: center; line-height: 1.2;"><span style="font-size: ${fontSize}; color: #FFFFFF; font-weight: bold; text-shadow: 1px 1px 2px rgba(0,0,0,0.8);">${this.point.name}</span><br><span style="font-size: 12px; color: #FFFFFF; text-shadow: 1px 1px 2px rgba(0,0,0,0.8);">${this.point.pct_change}%</span></div>`; }"""}}
                    ],
                    'data': treemap_data_nodes
                }]
            }
            treemap_container.clear()
            with treemap_container:
                ui.highchart(tm_config, extras=['treemap'], on_point_click=handle_point_click).classes('w-full h-full')

        # Tắt Loader và Hiện dashboard
        loader_overlay.classes(remove='flex opacity-100', add='opacity-0')
        await asyncio.sleep(0.3)
        loader_overlay.classes(add='hidden')
        dashboard_content.classes(remove='opacity-0', add='opacity-100')

    # Bắt đầu gọi dữ liệu khi vào trang
    ui.timer(0.1, load_live_data, once=True)
    reload_btn.on_click(load_live_data)
    
if __name__ == '__main__':
    ui.run()