from pathlib import Path

import pandas as pd
import pytest

from ten_goi.cau_hinh import CauHinh
from ten_goi.lam_sach import (
    BoAnhXaDiaBan,
    BoHopNhatDuLieu,
    BoLamSachBatDongSan,
    lam_sach,
    thong_ke_lam_sach,
)
from ten_goi.lop_co_so import DuLieuRongError, LoiDuLieuError, LoiHopNhatError, ThieuCotError
from ten_goi.nap import nap_du_lieu

TEP_MAU_BDS = Path(__file__).resolve().parent / "du_lieu_mau" / "mau_bds.csv"

# Dap so tinh tay tren mau_bds.csv (18 dong, xem chu thich tung dong trong test):
# - gia_tri_thieu = 1 o (ID 1002 thieu Price).
# - kieu_sai = 2 dong (ID 1003 Price < 0; ID 1017 ngay 31/02 khong ton tai).
# - ban_ghi_trung = 2 dong (ID 1001 lap; ID 1015 trung noi dung voi ID 1013).
# - danh_muc_chuan_hoa = 17 (Province, 17 dong con lai) + 2 (Property Type thua dau cach
#   o 2 dong ID 1001) + 1 (Location ID 1006 co hai dau cach) = 20 o.
DAP_SO_THONG_KE = {"gia_tri_thieu": 1, "ban_ghi_trung": 2, "kieu_sai": 2,
                   "danh_muc_chuan_hoa": 20}


def tao_gso_mau() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tao hai bang GSO nho dang da nap (JSON nguon thu, Excel nhom thu nhap)."""
    nguon = pd.DataFrame({
        "Địa phương": ["TP. Hồ Chí Minh"] * 3,
        "Năm": ["2021", "2024", "2025"],
        "Nguồn thu": ["Tổng số"] * 3,
        "gia_tri": [6007.58, 7105.85, 7898.91],
    })
    nhom = []
    for nam, gia_tri in (("2121", [6007.58, 2816.24, 11763.06]),
                         ("2024", [7105.85, 2948.99, 14509.94]),
                         ("Sơ bộ 2025", [7898.91, 4800.57, 12783.97])):
        for ten, gt in zip(["Bình quân chung", "Nhóm 1", "Nhóm 5"], gia_tri, strict=True):
            nhom.append({"Địa phương": "TP. Hồ Chí Minh", "Năm": nam,
                         "Nhóm thu nhập": ten, "gia_tri": gt})
    return nguon, pd.DataFrame(nhom)


def cau_hinh_2_nhom() -> CauHinh:
    """Cau hinh mac dinh nhung chi dung Nhom 1 va Nhom 5 (khop bang GSO mau)."""
    cfg = CauHinh.mac_dinh()
    du_lieu = {k: cfg[k] for k in CauHinh.KHOA_BAT_BUOC}
    du_lieu["phan_tich"] = {**du_lieu["phan_tich"], "cac_nhom_thu_nhap": ["Nhóm 1", "Nhóm 5"]}
    return CauHinh(du_lieu)


def test_lam_sach_khong_sua_dau_vao_va_on_dinh() -> None:
    """lam_sach khong sua df dau vao va goi hai lan cho cung ket qua."""
    df = nap_du_lieu(TEP_MAU_BDS)
    ban_sao = df.copy(deep=True)
    sau_1 = lam_sach(df)
    sau_2 = lam_sach(df)
    pd.testing.assert_frame_equal(df, ban_sao)
    pd.testing.assert_frame_equal(sau_1, sau_2)


def test_thong_ke_lam_sach_bat_bien_tinh_tay() -> None:
    """Kiem thu bat bien: thong_ke_lam_sach khop dap so tinh tay tren tep mau."""
    df = nap_du_lieu(TEP_MAU_BDS)
    sau = lam_sach(df)
    assert thong_ke_lam_sach(df, sau) == DAP_SO_THONG_KE
    assert list(sau["Listing ID"]) == ["1001", "1005", "1006", "1011", "1013", "1016"]


def test_lam_sach_pham_vi_dia_gioi_cu() -> None:
    """Loai Binh Duong cu, Ba Ria - Vung Tau cu, tinh khac; cach ly dia chi mau thuan."""
    df = nap_du_lieu(TEP_MAU_BDS)
    bo = BoLamSachBatDongSan()
    sau = bo.xu_ly(df)
    loai = {b["buoc"]: b["so_dong_loai"] for b in bo.luong_loc}
    assert loai["ngoai_dia_gioi_binh_duong_cu"] == 1
    assert loai["ngoai_dia_gioi_ba_ria_vung_tau_cu"] == 1
    assert loai["ngoai_dia_gioi_tinh_khac"] == 1
    assert loai["cach_ly_dia_chi_khong_xac_dinh"] == 1
    assert loai["cach_ly_dia_chi_mau_thuan"] == 1
    assert set(sau["Pham_Vi"]) == {"TP.HCM cũ"}
    assert list(sau["Quan_Huyen"]) == [
        "TP. Thủ Đức", "Quận 3", "Huyện Nhà Bè", "TP. Thủ Đức", "Huyện Hóc Môn", "Quận 1"
    ]
    assert list(sau["Khu_Vuc"]) == ["Nội thành", "Nội thành", "Ngoại thành",
                                    "Nội thành", "Ngoại thành", "Nội thành"]
    assert sum(int(b["so_dong_loai"]) for b in bo.luong_loc) == len(df) - len(sau)


def test_lam_sach_nguong_la_khoang_dong_va_bo_toa_do() -> None:
    """Don gia dung bang nguong 350 tr/m2 duoc giu; cot toa do bi loai khoi dau ra."""
    sau = lam_sach(nap_du_lieu(TEP_MAU_BDS))
    dong_bien = sau[sau["Listing ID"] == "1016"]
    assert float(dong_bien["Don_Gia_Trieu_M2"].iloc[0]) == pytest.approx(350.0)
    assert "Latitude" not in sau.columns and "Longitude" not in sau.columns


def test_lam_sach_bang_rong() -> None:
    """Ca bien: bang rong phai phat DuLieuRongError."""
    cfg = CauHinh.mac_dinh()
    with pytest.raises(DuLieuRongError):
        lam_sach(pd.DataFrame(columns=cfg["lam_sach"]["cot_bat_buoc"]))


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien: thieu cot bat buoc phai phat ThieuCotError."""
    with pytest.raises(ThieuCotError):
        lam_sach(pd.DataFrame({"Price": [4000.0], "Area": [70.0]}))


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien: cot Price toan NaN phai phat DuLieuRongError."""
    df = nap_du_lieu(TEP_MAU_BDS)
    df["Price"] = None
    with pytest.raises(DuLieuRongError):
        lam_sach(df)


def test_thong_ke_lam_sach_thieu_cot() -> None:
    """Ca bien: thong_ke_lam_sach tren bang thieu cot phai phat ThieuCotError."""
    df_loi = pd.DataFrame({"Price": [1000.0]})
    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(df_loi, df_loi)


def test_thong_ke_lam_sach_sau_khong_khop() -> None:
    """Ca bien: bang `sau` khong phai ket qua lam sach cua `truoc` thi bao loi."""
    df = nap_du_lieu(TEP_MAU_BDS)
    with pytest.raises(LoiDuLieuError):
        thong_ke_lam_sach(df, df)


def test_anh_xa_dia_ban_ten_duong_va_dia_chi_moi() -> None:
    """Khong nham ten duong thanh huyen; dia chi moi tra dung dia ban lich su."""
    bo = BoAnhXaDiaBan(CauHinh.mac_dinh())
    assert len(bo) == 168
    assert bo.phan_loai("Đường Bà Huyện Thanh Quan, Phường 9, Quận 3, TP. Hồ Chí Minh") == (
        "TP.HCM cũ", "Quận 3", "Nội thành")
    assert bo.phan_loai("Phường Bình Trưng, TP. Hồ Chí Minh(Mới)") == (
        "TP.HCM cũ", "TP. Thủ Đức", "Nội thành")
    assert bo.phan_loai("Phường Vũng Tàu, TP. Hồ Chí Minh(Mới)")[0] == "Bà Rịa - Vũng Tàu cũ"
    assert bo.phan_loai("Phường Tân Hòa, TP. Hồ Chí Minh") == (
        "TP.HCM cũ", "Quận Tân Bình", "Nội thành")


def test_hop_nhat_khong_nhan_dong_va_dung_nam_tham_chieu() -> None:
    """Ghep many_to_one: so dong giu nguyen, lay thu nhap nam tham chieu (2024)."""
    bds = lam_sach(nap_du_lieu(TEP_MAU_BDS))
    nguon, nhom = tao_gso_mau()
    gop, gso = BoHopNhatDuLieu(cau_hinh_2_nhom()).hop_nhat_tat_ca(bds, nguon, nhom)
    assert len(gop) == len(bds)
    assert set(gop["Nam_Thu_Nhap"]) == {2024}
    assert set(gop["Bình quân chung"]) == {7105.85}
    assert set(gso["Năm"]) == {2021, 2024, 2025}
    assert set(gso["Khop_Nguon"]) == {"both"}
    assert gso.loc[gso["Năm"] == 2025, "Trang_Thai"].iloc[0] == "Sơ bộ"


def test_hop_nhat_thieu_nam_tham_chieu() -> None:
    """Ca bien: khong co thu nhap nam tham chieu thi bao LoiHopNhatError (BLOCKED)."""
    bds = lam_sach(nap_du_lieu(TEP_MAU_BDS))
    nguon, nhom = tao_gso_mau()
    nguon = nguon[nguon["Năm"] != "2024"]
    nhom = nhom[nhom["Năm"] != "2024"]
    with pytest.raises(LoiHopNhatError):
        BoHopNhatDuLieu(cau_hinh_2_nhom()).hop_nhat_tat_ca(bds, nguon, nhom)


def test_chuan_hoa_nam_gso() -> None:
    """Sua 2121 -> 2021 chi khi co bang sua loi; 'So bo 2025' -> 2025."""
    assert BoHopNhatDuLieu.chuan_hoa_nam("2121", {2121: 2021}) == 2021
    assert BoHopNhatDuLieu.chuan_hoa_nam("2121") == 2121
    assert BoHopNhatDuLieu.chuan_hoa_nam("Sơ bộ 2025") == 2025
