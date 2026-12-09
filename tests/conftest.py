from pathlib import Path
import sys

import pandas as pd
import pytest

THU_MUC_SRC = Path(__file__).resolve().parents[1] / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

# Thu nhap GSO 2024 (nghin dong/nguoi/thang).
THU_NHAP_2024 = {"Bình quân chung": 7105.85, "Nhóm 1": 2948.99, "Nhóm 2": 4697.28,
                 "Nhóm 3": 5924.49, "Nhóm 4": 7476.78, "Nhóm 5": 14509.94}


@pytest.fixture
def bang_phan_tich_mau() -> pd.DataFrame:
    """Bang da lam sach va hop nhat thu nhap, du nho de tinh tay."""
    df = pd.DataFrame({
        "Price": [4000.0, 5000.0, 8000.0, 3000.0, 6000.0, 12000.0],
        "Area": [80.0, 100.0, 80.0, 60.0, 120.0, 100.0],
        "Property Type": ["Căn hộ chung cư", "Căn hộ chung cư", "Nhà riêng",
                          "Căn hộ chung cư", "Đất", "Nhà riêng"],
        "Quan_Huyen": ["TP. Thủ Đức", "Quận 7", "Quận 1", "Huyện Nhà Bè",
                       "Huyện Củ Chi", "Quận 1"],
        "Khu_Vuc": ["Nội thành", "Nội thành", "Nội thành", "Ngoại thành",
                    "Ngoại thành", "Nội thành"],
        "Nam_Thu_Nhap": [2024] * 6,
    })
    for cot, gia_tri in THU_NHAP_2024.items():
        df[cot] = gia_tri
    return df
