from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from vnstock import Quote


def phan_tich_co_phieu(ticker: str) -> dict:
    print(f"👉 [HỆ THỐNG] AI đang kích hoạt công cụ phân tích cho mã: '{ticker}'")
    
    """
    Tool: Phân tích giá đóng cửa 30 ngày gần nhất cho một mã chứng khoán.
    """
    """
    Tool: Phân tích giá đóng cửa 30 ngày gần nhất cho một mã chứng khoán.

    Trả về dictionary (JSON) gồm:
    - gia_hien_tai: giá đóng cửa gần nhất
    - gia_trung_binh: giá đóng cửa trung bình của toàn bộ 30 ngày
    - tin_hieu: "Mua" nếu gia_hien_tai > gia_trung_binh, ngược lại "Bán"
    """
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
        raise RuntimeError(f"Không lấy được dữ liệu giá cho {ma} trong 30 ngày qua.")

    dong_moi_nhat = df.iloc[-1]
    gia_hien_tai = float(dong_moi_nhat["close"])
    gia_trung_binh = float(df["close"].mean())

    tin_hieu = "Mua" if gia_hien_tai > gia_trung_binh else "Bán"

    return {
        "gia_hien_tai": gia_hien_tai,
        "gia_trung_binh": gia_trung_binh,
        "tin_hieu": tin_hieu,
    }


tool_schema = {
    "name": "phan_tich_co_phieu",
    "description": (
        "Phân tích giá đóng cửa 30 ngày gần nhất cho một mã chứng khoán và trả về "
        "gia_hien_tai, gia_trung_binh, và tin_hieu (Mua/Bán)."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "ticker": {
                "type": "string",
                "description": "Mã chứng khoán (ví dụ: VIC, VNM, FPT).",
            }
        },
        "required": ["ticker"],
        "additionalProperties": False,
    },
}


if __name__ == "__main__":
    _ = phan_tich_vic("VIC")