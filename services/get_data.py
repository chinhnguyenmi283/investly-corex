from vnstock import Vnstock, Company, Quote, Trading, Listing
import pandas as pd
import datetime
from sqlmodel import create_engine, SQLModel, Field, Session, select, text


engine = create_engine('sqlite:///data.db', echo=False)



listing =Listing(source='VCI')
list_vn30v = listing.symbols_by_group('VN30')

def get_latest_weekday(date_format: str = '%Y-%m-%d') -> str:
  """
  Lấy ngày làm việc gần nhất.
  Nếu hôm nay là cuối tuần (Thứ 7 hoặc Chủ Nhật), hàm sẽ trả về ngày Thứ 6 gần nhất.
  Ngược lại, trả về ngày hôm nay.

  Args:
      date_format (str): Định dạng chuỗi cho ngày trả về. Mặc định là 'YYYY-MM-DD'.

  Returns:
      str: Chuỗi ngày tháng đã được định dạng.
  """
  today = datetime.date.today()
  weekday = today.weekday() # Monday is 0 and Sunday is 6

  if weekday == 5: # Saturday
    # Nếu là Thứ 7, lùi lại 1 ngày để được Thứ 6
    latest_day = today - datetime.timedelta(days=1)
  elif weekday == 6: # Sunday
    # Nếu là Chủ Nhật, lùi lại 2 ngày để được Thứ 6
    latest_day = today - datetime.timedelta(days=2)
  else: # Weekday
    # Nếu là ngày trong tuần, trả về ngày hôm nay
    latest_day = today
  
  return latest_day.strftime(date_format)

def get_data_vn30(date: str) -> pd.DataFrame:
    """
    Lấy dữ liệu lịch sử giao dịch của 2 ngày gần nhất cho các cổ phiếu trong VN30.

    Args:
        date (str): Ngày cuối cùng cần lấy dữ liệu theo định dạng 'YYYY-MM-DD'.

    Returns:
        pd.DataFrame: DataFrame chứa dữ liệu lịch sử giao dịch của các cổ phiếu trong VN30.
    """
    con =[]
    for symbol in list_vn30v:
        quote = Quote(symbol=symbol, source='VCI')
        # Sử dụng last=2 để lấy 2 ngày giao dịch gần nhất trong khoảng thời gian đã cho.
        history = quote.history(start=date, end=date, interval='1D')
        history['symbol'] = symbol
        con.append(history)
    df = pd.concat(con).reset_index(drop=True)
    return df


class trading_history(SQLModel, table=True):
    __tablename__ = 'ft_trading_history'
    id: int | None = Field(default=None, primary_key=True)
    symbol: str
    date: datetime.date
    open: float
    high: float
    low: float
    close: float
    volume: int

class company_info(SQLModel, table=True):
    __tablename__ = 'dm_company_info'
    id: int | None = Field(default=None, primary_key=True)
    symbol: str 
    organ_name: str | None
    icb_name3: str | None
    icb_name2: str | None
    icb_name4: str | None
    com_type_code: str | None
    icb_code1: str | None
    icb_code2: str | None
    icb_code3: str | None
    icb_code4: str | None


def create_db_and_tables():
    """
    Tạo cơ sở dữ liệu và tất cả các bảng được định nghĩa bởi SQLModel.
    """
    SQLModel.metadata.create_all(engine)
    print("Cơ sở dữ liệu và các bảng đã được tạo (nếu chưa tồn tại).")

def drop_table(table_name: str):
    """
    Xoá một bảng khỏi cơ sở dữ liệu.

    Args:
        table_name (str): Tên của bảng cần xoá (ví dụ: 'dm_company_info').
    """
    with engine.connect() as conn:
        # Sử dụng text() để thực thi câu lệnh SQL an toàn
        conn.execute(text(f"DROP TABLE IF EXISTS {table_name}"))
        conn.commit()
        print(f"Bảng '{table_name}' đã được xoá (nếu tồn tại).")

def load_company_info(df: pd.DataFrame):
    """
    Tải dữ liệu từ DataFrame thông tin công ty vào bảng dm_company_info.
    Hàm sẽ kiểm tra và bỏ qua nếu mã cổ phiếu đã tồn tại.
    """
    with Session(engine) as session:
        for _, row in df.iterrows():
            # Kiểm tra xem mã cổ phiếu đã tồn tại trong DB chưa
            statement = select(company_info).where(company_info.symbol == row['symbol'])
            existing = session.exec(statement).first()
            if not existing:
                # Ánh xạ các cột từ DataFrame (thường là camelCase) sang model (snake_case)
                info = company_info(
                    symbol=row.get('symbol'),
                    organ_name=row.get('organ_name'),
                    icb_name2=row.get('icb_name2'),
                    icb_name3=row.get('icb_name3'),
                    icb_name4=row.get('icb_name4'),
                    com_type_code=row.get('comTypeCode'),
                    icb_code1=row.get('icb_code1'),
                    icb_code2=row.get('icb_code2'),
                    icb_code3=row.get('icb_code3'),
                    icb_code4=row.get('icb_code4')
                )
                session.add(info)
        session.commit()
        print(f"Đã xử lý và tải dữ liệu cho {len(df)} công ty.")

def load_trading_history(df: pd.DataFrame):
    """
    Tải dữ liệu từ DataFrame lịch sử giao dịch vào bảng ft_trading_history.
    Hàm sẽ kiểm tra và bỏ qua nếu bản ghi đã tồn tại (dựa trên ngày và mã cổ phiếu).
    """
    with Session(engine) as session:
        for _, row in df.iterrows():
            # Kiểm tra xem bản ghi đã tồn tại trong DB chưa
            statement = select(trading_history).where(
                trading_history.date == row['time'], 
                trading_history.symbol == row['symbol'])
            existing = session.exec(statement).first()

            if not existing:
                # Ánh xạ các cột từ DataFrame sang model
                history_record = trading_history(
                    date=row.get('time'),
                    symbol=row.get('symbol'),
                    open=row.get('open'),
                    high=row.get('high'),
                    low=row.get('low'),
                    close=row.get('close'),
                    volume=row.get('volume')
                )
                session.add(history_record)

        session.commit()
        print(f"Đã xử lý và tải dữ liệu lịch sử giao dịch.")







#======================== MAIN EXECUTION ==========================
list_company = listing.symbols_by_industries()
trading_data = get_data_vn30(get_latest_weekday())

drop_table('dm_company_info')
drop_table('ft_trading_history')
create_db_and_tables()
load_company_info(list_company)
load_trading_history(trading_data)