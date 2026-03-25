from __future__ import annotations

import os
from typing import Any

try:
    import requests
except ModuleNotFoundError as e:  # pragma: no cover
    raise ModuleNotFoundError(
        "Missing dependency 'requests'. Install with: pip install requests"
    ) from e

try:
    from fastmcp import FastMCP
except ModuleNotFoundError as e:  # pragma: no cover
    raise ModuleNotFoundError(
        "Missing dependency 'fastmcp'. Install with: pip install fastmcp"
    ) from e


OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_TIMEOUT_S = float(os.getenv("WEATHER_MCP_TIMEOUT_S", "12"))


mcp = FastMCP("Weather MCP (Open-Meteo)")


def _validate_coords(latitude: Any, longitude: Any) -> tuple[float, float] | str:
    try:
        lat = float(latitude)
        lon = float(longitude)
    except (TypeError, ValueError):
        return "Lỗi: `latitude` và `longitude` phải là số (float/int)."

    if not (-90.0 <= lat <= 90.0):
        return "Lỗi: `latitude` phải nằm trong khoảng [-90, 90]."
    if not (-180.0 <= lon <= 180.0):
        return "Lỗi: `longitude` phải nằm trong khoảng [-180, 180]."
    return lat, lon


@mcp.tool()
def get_current_weather(latitude: float, longitude: float) -> str:
    """
    Lấy nhiệt độ hiện tại (temperature_2m) tại tọa độ (latitude, longitude) từ Open-Meteo.

    Cách dùng (ví dụ):
    - get_current_weather(latitude=21.0278, longitude=105.8342)

    Đầu ra:
    - Thành công: chuỗi tiếng Việt mô tả nhiệt độ hiện tại và thời điểm đo.
    - Thất bại: chuỗi tiếng Việt mô tả lỗi (không throw exception) để LLM hiểu.
    """
    validated = _validate_coords(latitude, longitude)
    if isinstance(validated, str):
        return validated
    lat, lon = validated

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m",
        "timezone": "auto",
        "temperature_unit": "celsius",
    }

    try:
        resp = requests.get(
            OPEN_METEO_FORECAST_URL,
            params=params,
            timeout=DEFAULT_TIMEOUT_S,
            headers={"User-Agent": "weather-mcp/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.Timeout:
        return "Lỗi: Hết thời gian kết nối đến API Open-Meteo."
    except requests.exceptions.RequestException as e:
        return f"Lỗi: Không gọi được API Open-Meteo: {e}"
    except ValueError:
        return "Lỗi: Phản hồi từ Open-Meteo không hợp lệ (không phải JSON)."

    current = data.get("current") or {}
    temp = current.get("temperature_2m")
    obs_time = current.get("time")
    if temp is None:
        return "Lỗi: Open-Meteo không trả về được `temperature_2m` cho tọa độ này."

    if obs_time:
        return f"Nhiệt độ hiện tại tại ({lat:.4f}, {lon:.4f}) là {temp}°C (lúc {obs_time})."
    return f"Nhiệt độ hiện tại tại ({lat:.4f}, {lon:.4f}) là {temp}°C."


@mcp.tool()
def get_weather_forecast(latitude: float, longitude: float) -> str:
    """
    Lấy dự báo thời tiết trong 3 ngày tới tại tọa độ (latitude, longitude) từ Open-Meteo.

    API sử dụng endpoint /v1/forecast với nhóm tham số `daily`.

    Cách dùng (ví dụ):
    - get_weather_forecast(latitude=10.8231, longitude=106.6297)

    Đầu ra:
    - Thành công: chuỗi tiếng Việt liệt kê cho từng ngày: nhiệt độ min/max (°C).
    - Thất bại: chuỗi tiếng Việt mô tả lỗi (không throw exception) để LLM hiểu.
    """
    validated = _validate_coords(latitude, longitude)
    if isinstance(validated, str):
        return validated
    lat, lon = validated

    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_min,temperature_2m_max,weather_code",
        "timezone": "auto",
        "forecast_days": 3,
        "temperature_unit": "celsius",
    }

    try:
        resp = requests.get(
            OPEN_METEO_FORECAST_URL,
            params=params,
            timeout=DEFAULT_TIMEOUT_S,
            headers={"User-Agent": "weather-mcp/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.Timeout:
        return "Lỗi: Hết thời gian kết nối đến API Open-Meteo."
    except requests.exceptions.RequestException as e:
        return f"Lỗi: Không gọi được API Open-Meteo: {e}"
    except ValueError:
        return "Lỗi: Phản hồi từ Open-Meteo không hợp lệ (không phải JSON)."

    daily = data.get("daily") or {}
    times = daily.get("time") or []
    tmin = daily.get("temperature_2m_min") or []
    tmax = daily.get("temperature_2m_max") or []

    if not times or len(times) < 3:
        return "Lỗi: Open-Meteo không trả về đủ dữ liệu dự báo 3 ngày."

    # Đảm bảo độ dài mảng khớp để tránh lỗi khi index
    n = min(3, len(times), len(tmin), len(tmax))
    if n <= 0:
        return "Lỗi: Dữ liệu dự báo không hợp lệ."

    lines = [f"Dự báo 3 ngày tới cho ({lat:.4f}, {lon:.4f}) (°C):"]
    for i in range(n):
        date = times[i]
        min_v = tmin[i]
        max_v = tmax[i]
        lines.append(f"- {date}: min {min_v}°C, max {max_v}°C")

    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")
