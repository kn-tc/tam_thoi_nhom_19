import pandas as pd
import pytest

from ten_goi.lam_sach import BoLamSachBatDongSan, lam_sach, thong_ke_lam_sach
from ten_goi.lop_co_so import ThieuCotError


def tao_bang_mau_nho() -> pd.DataFrame:
    """Tao bang du lieu mau nho gom 5 dong co du 4 loai khuyet tat de tinh tay."""
    return pd.DataFrame(
        {
            "Title": ["Tin A", "Tin A", "Tin B", "Tin C", "Tin D"],
            "Price": [5000.0, 5000.0, None, -100.0, 8000.0],
            "Area": [50.0, 50.0, 60.0, 40.0, 80.0],
            "Location": [
                "Phường A, Quận 9, TP. Hồ Chí Minh",
                "Phường A, Quận 9, TP. Hồ Chí Minh",
                "Quận 1, TP. Hồ Chí Minh",
                "Quận 7, TP. Hồ Chí Minh",
                "Huyện Nhà Bè, TP. Hồ Chí Minh",
            ],
            "Listing ID": [101.0, 101.0, 102.0, 103.0, 104.0],
            "Property Type": ["Nhà riêng ", "Nhà riêng ", "Đất", "Nhà riêng", "Căn hộ"],
            "Province": [
                "tp-ho-chi-minh",
                "tp-ho-chi-minh",
                "tp-ho-chi-minh",
                "tp-ho-chi-minh",
                "tp-ho-chi-minh",
            ],
            "Last Updated Date": [
                "30/09/2025 16:24",
                "30/09/2025 16:24",
                "30/09/2025 16:24",
                "30/09/2025 16:24",
                "30/09/2025 16:24",
            ],
        }
    )


def test_lam_sach_tinh_bat_bien_va_tinh_tay() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi so lieu tinh tay va tinh idempotent."""
    df_truoc = tao_bang_mau_nho()
    df_ban_sao = df_truoc.copy(deep=True)

    df_sau_1 = lam_sach(df_truoc)
    df_sau_2 = lam_sach(df_truoc)

    # 1. Khong lam thay doi bang goc va goi 2 lan ra ket qua bang nhau
    pd.testing.assert_frame_equal(df_truoc, df_ban_sao)
    pd.testing.assert_frame_equal(df_sau_1, df_sau_2)

    # 2. So sanh thong ke voi dap an tinh tay:
    # - 1 o thieu o Price (Tin B)
    # - 1 dong kieu/gia tri sai Price <= 0 (Tin C)
    # - 1 dong trung Listing ID 101 (Tin A lap lai)
    # - Con lai 2 dong hop le (Tin A va Tin D) deu chuan hoa Province -> 2 o danh muc
    tk = thong_ke_lam_sach(df_truoc, df_sau_1)
    assert tk == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 3,
    }
    assert len(df_sau_1) == 2
    assert df_sau_1.loc[0, "Quan_Huyen"] == "TP. Thủ Đức"
    assert df_sau_1.loc[0, "Don_Gia_Trieu_M2"] == 100.0


def test_lam_sach_bang_rong() -> None:
    """Kiem thu ca bien 1: bang co du cot nhung 0 dong."""
    df_rong = pd.DataFrame(columns=BoLamSachBatDongSan.COT_BAT_BUOC)
    df_ket_qua = lam_sach(df_rong)
    assert df_ket_qua.empty
    assert "Don_Gia_Trieu_M2" in df_ket_qua.columns


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Kiem thu ca bien 2: thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu_cot = pd.DataFrame({"Title": ["Tin 1"], "Price": [1000.0]})
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu_cot)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Kiem thu ca bien 3: cot Price toan gia tri NaN."""
    df_toan_nan = tao_bang_mau_nho()
    df_toan_nan["Price"] = None

    df_sau = lam_sach(df_toan_nan)
    tk = thong_ke_lam_sach(df_toan_nan, df_sau)
    assert df_sau.empty
    assert tk["gia_tri_thieu"] == 5