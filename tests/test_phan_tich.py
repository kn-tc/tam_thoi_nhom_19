import pandas as pd
import pytest

from ten_goi.lop_co_so import DuLieuRongError, ThieuCotError
from ten_goi.phan_tich import BoPhanTich, tong_hop, tra_loi_cau_hoi


def tao_bang_phan_tich_mau() -> pd.DataFrame:
    """Tao bang du lieu mau da lam sach va hop nhat thu nhap cho kiem thu phan tich."""
    return pd.DataFrame(
        {
            "Price": [4000.0, 5000.0, 8000.0, 3000.0, 6000.0, 12000.0],
            "Area": [70.0, 80.0, 80.0, 65.0, 120.0, 100.0],
            "Property Type": [
                "Căn hộ chung cư",
                "Căn hộ chung cư",
                "Nhà riêng",
                "Căn hộ chung cư",
                "Đất",
                "Nhà riêng",
            ],
            "Quan_Huyen": [
                "TP. Thủ Đức",
                "Quận 7",
                "Quận 1",
                "Huyện Nhà Bè",
                "Huyện Củ Chi",
                "Quận 1",
            ],
            "Khu_Vuc": [
                "Nội thành",
                "Nội thành",
                "Nội thành",
                "Ngoại thành",
                "Ngoại thành",
                "Nội thành",
            ],
            "Bình quân chung": [7898.91] * 6,
            "Nhóm 1": [4800.57] * 6,
            "Nhóm 2": [6011.53] * 6,
            "Nhóm 3": [7262.06] * 6,
            "Nhóm 4": [8656.60] * 6,
            "Nhóm 5": [12783.97] * 6,
        }
    )


def test_tong_hop_truong_hop_thuong() -> None:
    """Kiem thu tong_hop theo Khu_Vuc tinh dung so tin va so nam trung vi."""
    df = tao_bang_phan_tich_mau()
    kq = tong_hop(df, ["Khu_Vuc"])

    assert set(kq["Khu_Vuc"]) == {"Nội thành", "Ngoại thành"}
    assert int(kq["so_tin"].sum()) == 6
    assert "so_nam_trung_vi" in kq.columns
    noi_thanh = kq[kq["Khu_Vuc"] == "Nội thành"].iloc[0]
    ngoai_thanh = kq[kq["Khu_Vuc"] == "Ngoại thành"].iloc[0]
    assert noi_thanh["so_nam_trung_vi"] > ngoai_thanh["so_nam_trung_vi"]


def test_tong_hop_thieu_cot_nhom() -> None:
    """Kiem thu ca bien: ten cot trong `theo` khong co trong df phai phat ThieuCotError."""
    df = tao_bang_phan_tich_mau()
    with pytest.raises(ThieuCotError):
        tong_hop(df, ["Cot_Khong_Ton_Tai"])


def test_tong_hop_bang_rong() -> None:
    """Kiem thu ca bien: bang rong phai phat DuLieuRongError."""
    df_rong = tao_bang_phan_tich_mau().iloc[0:0]
    with pytest.raises(DuLieuRongError):
        tong_hop(df_rong, ["Khu_Vuc"])


def test_tra_loi_cau_hoi_truong_hop_thuong() -> None:
    """Kiem thu tra_loi_cau_hoi tra ve tu dien day du khoa va gia tri hop le."""
    df = tao_bang_phan_tich_mau()
    bo_pt = BoPhanTich()
    kq = bo_pt.tra_loi_cau_hoi(df)
    kq_ham = tra_loi_cau_hoi(df)

    assert kq == kq_ham
    assert len(bo_pt) == 6
    assert kq["quan_huyen_cao_nhat"] == "Quận 1"
    assert kq["thang_1m2_noi_thanh"] > kq["thang_1m2_ngoai_thanh"]
    assert kq["thang_1m2_nhom_1_can_ho"] > kq["thang_1m2_nhom_5_can_ho"]
    assert kq["ty_so_nhom_1_tren_nhom_5"] > 2.0


def test_tra_loi_cau_hoi_cot_gia_toan_nan() -> None:
    """Kiem thu ca bien: cot Price toan NaN phai phat DuLieuRongError."""
    df = tao_bang_phan_tich_mau()
    df["Price"] = None
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(df)
