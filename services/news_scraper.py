import requests
from bs4 import BeautifulSoup
from typing import List
from dataclasses import dataclass
import os

@dataclass
class NewsArticle:
    """Lớp dữ liệu để lưu trữ thông tin một bài báo."""
    title: str
    link: str
    source: str
    published_date: str
    summary: str = ""

def scrape_cafef(symbol: str, max_articles: int = 5) -> List[NewsArticle]:
    """
    Lấy tin tức về một mã cổ phiếu từ CafeF.

    Args:
        symbol (str): Mã cổ phiếu (ví dụ: 'FPT').
        max_articles (int): Số lượng bài báo tối đa cần lấy.

    Returns:
        List[NewsArticle]: Danh sách các bài báo tìm được.
    """
    url = f"https://finance.vietstock.vn/{symbol}/tin-tuc-su-kien.htm"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    articles = []
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Báo lỗi nếu request không thành công

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Selector CSS để tìm các mục tin tức.
        # Lưu ý: Cấu trúc website có thể thay đổi, selector này có thể cần cập nhật.
        news_items = soup.select('div.content > ul.list-group > li.list-group-item')

        for item in news_items[:max_articles]:
            title_element = item.select_one('h3 > a')
            summary_element = item.select_one('p.sapo')
            date_element = item.select_one('span.date, .time-ago')

            if title_element and title_element.has_attr('href'):
                title = title_element.get_text(strip=True)
                link = title_element['href']
                if not link.startswith('http'):
                    link = "https://s.cafef.vn" + link
                
                summary = summary_element.get_text(strip=True) if summary_element else "Không có tóm tắt."
                published_date = date_element.get_text(strip=True).replace('\n', ' ').replace('\r', '').strip() if date_element else "Không rõ ngày"

                articles.append(NewsArticle(
                    title=title, link=link, source='CafeF',
                    published_date=published_date, summary=summary
                ))
    except requests.RequestException as e:
        print(f"Lỗi khi lấy tin từ CafeF: {e}")
    return articles

def scrape_f319(symbol: str, max_articles: int = 10) -> List[NewsArticle]:
    """
    Lấy các chủ đề thảo luận về một mã cổ phiếu từ diễn đàn F319 qua công cụ tìm kiếm.
    """
    url = "https://f319.com/search/search"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    # Payload để gửi dữ liệu tìm kiếm như một Form
    payload = {
        'keywords': symbol,
        't': 'post',        # Tìm trong bài viết
        'o': 'date',        # Sắp xếp theo ngày mới nhất
        'c[node]': '3'      # 3 là Box "Thị trường chứng khoán"
    }
    
    articles = []
    try:
        # Sử dụng Session để tự động theo dõi redirect (302) tới URL kết quả (/search/1234567/?q=...)
        session = requests.Session()
        response = session.post(url, data=payload, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Tìm các kết quả tìm kiếm (trong trang search, XenForo dùng class searchResult)
        threads = soup.select('li.searchResult, li.discussionListItem')

        for thread in threads[:max_articles]:
            title_element = thread.select_one('h3.title a')
            date_element = thread.select_one('.DateTime')
            author_element = thread.select_one('.username')
            snippet_element = thread.select_one('.snippet')

            if title_element and title_element.has_attr('href'):
                title = title_element.get_text(strip=True)
                link = title_element['href']
                if not link.startswith('http'):
                    link = "https://f319.com/" + link.lstrip('/')
                
                author = author_element.get_text(strip=True) if author_element else "Ẩn danh"
                summary = snippet_element.get_text(strip=True) if snippet_element else f"Thảo luận trên F319 bởi: {author}"
                
                # Lấy ngày tháng, ưu tiên lấy từ attribute 'title' để có thời gian chính xác
                published_date = date_element.get('title') if date_element and date_element.has_attr('title') else (date_element.get_text(strip=True) if date_element else "Không rõ ngày")

                articles.append(NewsArticle(
                    title=title, link=link, source='F319',
                    published_date=published_date, summary=summary
                ))
    except requests.RequestException as e:
        print(f"Lỗi khi lấy tin từ F319: {e}")
    return articles

def save_f319_discussions_to_file(symbol: str, max_articles: int = 10, output_dir: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')) -> str:
    """
    Lấy link từ kết quả tìm kiếm của F319, truy cập vào từng link để cào nội dung 
    thảo luận ở trang đầu tiên và lưu vào file Markdown (.md).
    """
    articles = scrape_f319(symbol, max_articles)
    if not articles:
        print(f"Không tìm thấy bài viết nào cho mã {symbol} trên F319.")
        return ""

    filename = os.path.join(output_dir, f"{symbol}_f319_discussions.md")
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"# Các thảo luận mới nhất về mã {symbol.upper()} trên F319\n\n")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        session = requests.Session()
        
        for i, article in enumerate(articles, 1):
            f.write(f"## {i}. {article.title}\n")
            f.write(f"- **Link:** {article.link}\n")
            f.write(f"- **Ngày tạo bài:** {article.published_date}\n\n")
            
            try:
                resp = session.get(article.link, headers=headers, timeout=15)
                resp.raise_for_status()
                soup = BeautifulSoup(resp.content, 'html.parser')
                
                # Lấy danh sách các bình luận/bài viết trong trang thảo luận (XenForo dùng li.message)
                messages = soup.select('li.message')
                if not messages:
                    f.write("*Không có nội dung hoặc trang yêu cầu đăng nhập.*\n\n")
                    continue
                    
                for msg in messages:
                    author_elem = msg.select_one('.username')
                    author = author_elem.get_text(strip=True) if author_elem else "Ẩn danh"
                    
                    date_elem = msg.select_one('.DateTime')
                    date_str = date_elem.get('title') if date_elem and date_elem.has_attr('title') else (date_elem.get_text(strip=True) if date_elem else "")
                    
                    content_elem = msg.select_one('blockquote.messageText')
                    if content_elem:
                        text = content_elem.get_text(separator="\n", strip=True)
                        f.write(f"**[{author}]** *( {date_str} )*:\n{text}\n\n---\n\n")
            
            except Exception as e:
                f.write(f"*Lỗi khi tải trang này: {e}*\n\n")
                
    print(f"Đã lưu nội dung thảo luận vào file: {filename}")
    return filename

def get_news_for_stock(symbol: str) -> List[NewsArticle]:
    """Tổng hợp tin tức từ nhiều nguồn cho một mã cổ phiếu."""
    all_news = []
    all_news.extend(scrape_cafef(symbol))
    all_news.extend(scrape_f319(symbol))
    # Có thể thêm các nguồn khác ở đây trong tương lai
    return all_news