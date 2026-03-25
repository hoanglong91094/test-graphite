from mcp.server.fastmcp import FastMCP
from vnstock import Quote
from datetime import date, timedelta

# 1. Khởi tạo MCP Server của riêng bạn
mcp = FastMCP("VietStockServer")

# 2. Đăng ký Tool với MCP (Chỉ cần thêm @mcp.tool() lên trên hàm)
@mcp.tool()
def phan_tich_co_phieu(ticker: str) -> str:
    """Phân tích giá đóng cửa 30 ngày qua cho mã chứng khoán (VD: VIC, FPT)."""
    try:
        ma = ticker.strip().upper()
        ngay_ket_thuc = date.today()
        ngay_bat_dau = ngay_ket_thuc - timedelta(days=30)
        
        quote = Quote(symbol=ma, source="KBS")
        df = quote.history(
            start=ngay_bat_dau.strftime("%Y-%m-%d"),
            end=ngay_ket_thuc.strftime("%Y-%m-%d"),
            interval="1D",
        )
        
        if df is None or df.empty:
            return f"Báo cáo AI: Không tìm thấy dữ liệu cho mã {ma}."
            
        gia_hien_tai = float(df.iloc[-1]["close"])
        gia_trung_binh = float(df["close"].mean())
        tin_hieu = "NÊN MUA" if gia_hien_tai > gia_trung_binh else "CẦN QUAN SÁT THÊM"
        
        # MCP ưu tiên trả về Text sạch sẽ để AI dễ đọc
        return f"Mã {ma}: Giá hiện tại {gia_hien_tai}, Giá trung bình 30 ngày {gia_trung_binh:.2f}. Tín hiệu: {tin_hieu}"
    
    except Exception as e:
        return f"Báo cáo AI: Bị lỗi mạng hoặc lỗi dữ liệu khi tải mã {ticker} ({str(e)})"

if __name__ == "__main__":
    # 3. Mở cổng kết nối MCP bằng luồng tiêu chuẩn (stdio)
    mcp.run(transport='stdio')