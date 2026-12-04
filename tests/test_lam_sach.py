from pathlib import Path
import pandas as pd
import pytest

from ten_goi.cau_hinh import CauHinh
from ten_goi.lam_sach import (
    BoHopNhatDuLieu,
    BoLamSachBatDongSan,
    lam_sach,
    thong_ke_lam_sach,
)
from ten_goi.lop_co_so import DuLieuRongError, ThieuCotError
from ten_goi.nap import nap_du_lieu

TEP_MAU_BDS = Path(__file__).resolve().parent / "du_lieu_mau" / "mau_bds.csv"


def test_lam_sach_tinh_bat_bien_va_tinh_tay() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi so lieu tinh tay tren tep mau."""
    df_truoc = nap_du_lieu(TEP_MAU_BDS)
    ban_sao_goc = df_truoc.copy(deep=True)

    df_sau_1 = lam_sach(df_truoc)
    df_sau_2 = lam_sach(df_truoc)

    # 1. Khong sua df truyen vao va goi 2 lan cho ket qua giong het nhau
    pd.testing.assert_frame_equal(df_truoc, ban_sao_goc)
    pd.testing.assert_frame_equal(df_sau_1, df_sau_2)

    # 2. Doi chieu so lieu tinh tay tren mau_bds.csv (7 dong):
    # - gia_tri_thieu: 1 (dong ID 1002 thieu Price)
    # - kieu_sai: 2 (dong ID 1003 Price=-500 <= 0, va dong ID 1004 Can ho 62000/95 > 350 tr/m2)
    # - ban_ghi_trung: 1 (dong ID 1001 lap lai)
    # - danh_muc_chuan_hoa: 6 (Province doi o 6 dong khong thieu) + 2 (Property Type du dau cach
    #   o 2 dong ID 1001) = 8
    # - Con lai 3 dong sach: ID 1001 (TP. Thu Duc, Noi thanh), ID 1005 (Quan 3, Noi thanh),
    #   ID 1006 (Huyen Nha Be, Ngoai thanh)
    tk = thong_ke_lam_sach(df_truoc, df_sau_1)
    assert tk == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 8,
    }
    assert len(df_sau_1) == 3
    assert df_sau_1.loc[0, "Quan_Huyen"] == "TP. Thủ Đức"
    assert df_sau_1.loc[0, "Khu_Vuc"] == "Nội thành"
    # Kiem tra khong nham 'Duong Ba Huyen Thanh Quan' thanh ten huyen
    assert df_sau_1.loc[1, "Quan_Huyen"] == "Quận 3"
    assert df_sau_1.loc[1, "Khu_Vuc"] == "Nội thành"
    assert df_sau_1.loc[2, "Quan_Huyen"] == "Huyện Nhà Bè"
    assert df_sau_1.loc[2, "Khu_Vuc"] == "Ngoại thành"


def test_lam_sach_bang_rong() -> None:
    """Kiem thu ca bien 1: bang rong (0 dong) phai phat DuLieuRongError."""
    cfg = CauHinh.mac_dinh()
    df_rong = pd.DataFrame(columns=cfg["lam_sach"]["cot_bat_buoc"])
    with pytest.raises(DuLieuRongError):
        lam_sach(df_rong)


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Kiem thu ca bien 2: thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu_cot = pd.DataFrame({"Price": [4000.0], "Area": [70.0]})
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu_cot)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Kiem thu ca bien 3: cot Price toan NaN phai phat DuLieuRongError."""
    df_toan_nan = nap_du_lieu(TEP_MAU_BDS)
    df_toan_nan["Price"] = None
    with pytest.raises(DuLieuRongError):
        lam_sach(df_toan_nan)


def test_thong_ke_lam_sach_du_bon_khoa_va_dunder() -> None:
    """Kiem thu ham thong_ke_lam_sach va phuong thuc __len__ cua BoLamSachBatDongSan."""
    df_truoc = nap_du_lieu(TEP_MAU_BDS)
    bo_ls = BoLamSachBatDongSan()
    df_sau = bo_ls.xu_ly(df_truoc)
    tk = thong_ke_lam_sach(df_truoc, df_sau)

    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) and v >= 0 for v in tk.values())
    assert len(bo_ls) == len(df_sau) == 3


def test_thong_ke_lam_sach_thieu_cot() -> None:
    """Kiem thu ca bien: thong_ke_lam_sach tren bang thieu cot phai phat ThieuCotError."""
    df_loi = pd.DataFrame({"Price": [1000.0]})
    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(df_loi, df_loi)


def test_hop_nhat_sua_loi_nam_gso() -> None:
    """Kiem thu chuan hoa nam '2121' -> 2021 va 'So bo 2025' -> 2025."""
    assert BoHopNhatDuLieu.chuan_hoa_nam("2121") == 2021
    assert BoHopNhatDuLieu.chuan_hoa_nam("Sơ bộ 2025") == 2025
