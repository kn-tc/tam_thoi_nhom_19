import pandas as pd
import pytest

from ten_goi.lop_co_so import DuLieuRongError, GiaTriKhongHopLeError, ThieuCotError
from ten_goi.phan_tich import BoPhanTich, tong_hop, tra_loi_cau_hoi


def test_tong_hop_truong_hop_thuong(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Tong hop theo loai hinh x khu vuc: dung so tin, trung vi, va du luoi to hop."""
    kq = tong_hop(bang_phan_tich_mau, ["Property Type", "Khu_Vuc"])
    assert len(kq) == 6  # 3 loai hinh x 2 khu vuc, ke ca to hop khong co tin
    can_ho_noi = kq[(kq["Property Type"] == "Căn hộ chung cư")
                    & (kq["Khu_Vuc"] == "Nội thành")].iloc[0]
    assert can_ho_noi["so_tin"] == 2
    assert can_ho_noi["gia_trung_vi_trieu"] == pytest.approx(4500.0)
    assert can_ho_noi["don_gia_trung_vi_trieu_m2"] == pytest.approx(50.0)
    nha_rieng_ngoai = kq[(kq["Property Type"] == "Nhà riêng")
                         & (kq["Khu_Vuc"] == "Ngoại thành")].iloc[0]
    assert nha_rieng_ngoai["so_tin"] == 0 and not nha_rieng_ngoai["du_mau"]


def test_tong_hop_thieu_cot_nhom(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: cot trong `theo` khong ton tai phai phat ThieuCotError."""
    with pytest.raises(ThieuCotError):
        tong_hop(bang_phan_tich_mau, ["Cot_Khong_Ton_Tai"])


def test_tong_hop_bang_rong(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: bang rong phai phat DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        tong_hop(bang_phan_tich_mau.iloc[0:0], ["Khu_Vuc"])


def test_tra_loi_cau_hoi_dung_don_vi_tinh_tay(bang_phan_tich_mau: pd.DataFrame) -> None:
    """PIR = median(P)/(12Y), Y = nghin dong/1000; doi chieu so tinh tay."""
    df = bang_phan_tich_mau
    bo = BoPhanTich()
    kq = bo.tra_loi_cau_hoi(df)
    y = 7105.85 / 1000.0
    # Can ho: gia 3000, 4000, 5000 -> trung vi 4000; don gia 50, 50, 50 -> 50 tr/m2.
    assert kq["pir_tong_gia_can_ho_nam"] == pytest.approx(round(4000 / (12 * y), 2))
    assert kq["thang_thu_nhap_1m2_can_ho"] == pytest.approx(round(50 / y, 2))
    assert kq["pir_dien_tich_chuan_can_ho_nam"] == pytest.approx(round(60 * 50 / (12 * y), 2))
    assert kq["pir_tong_gia_can_ho_nhom_thap_nhat_nam"] == pytest.approx(
        round(4000 / (12 * 2.94899), 2))
    assert kq["ty_so_thu_nhap_nhom_cao_nhat_tren_thap_nhat"] == pytest.approx(
        round(14509.94 / 2948.99, 2))
    assert kq["nam_thu_nhap_tham_chieu"] == 2024
    assert kq == tra_loi_cau_hoi(df) and len(bo) == 6


def test_tra_loi_cau_hoi_thu_nhap_bang_0(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: thu nhap bang 0 (mau so) phai phat GiaTriKhongHopLeError."""
    df = bang_phan_tich_mau
    df["Bình quân chung"] = 0.0
    with pytest.raises(GiaTriKhongHopLeError):
        tra_loi_cau_hoi(df)


def test_tra_loi_cau_hoi_cot_gia_toan_nan(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: cot Price toan NaN phai phat DuLieuRongError."""
    df = bang_phan_tich_mau
    df["Price"] = None
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(df)


def test_tra_loi_cau_hoi_du_lieu_thay_doi(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Gia tang gap doi thi PIR tang gap doi (khong co gia tri viet co dinh)."""
    df = bang_phan_tich_mau
    goc = tra_loi_cau_hoi(df)
    df["Price"] = df["Price"] * 2
    moi = tra_loi_cau_hoi(df)
    assert moi["pir_tong_gia_can_ho_nam"] == pytest.approx(2 * goc["pir_tong_gia_can_ho_nam"],
                                                           abs=0.02)
