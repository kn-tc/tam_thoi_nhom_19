"""Cac lop va ham tinh chi so kha nang tiep can nha o va tra loi cau hoi phan tich.

Quy uoc: P la gia chao ban (trieu dong), A la dien tich (m2), Y la thu nhap binh quan dau
nguoi mot thang (trieu dong). Cac chi so tinh tren trung vi, chi lam tron khi hien thi.
"""

import itertools
import logging

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuRongError, GiaTriKhongHopLeError, ThieuCotError

logger = logging.getLogger(__name__)


class BoPhanTich:
    """Lop tinh chi so gia/thu nhap theo nhom va rut ra cac con so tra loi cau hoi."""

    COT_CO_BAN = ("Price", "Area", "Property Type", "Quan_Huyen", "Khu_Vuc")

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo phan tich voi doi tuong cau hinh (quan he chua).

        Tham so:
            cau_hinh: doi tuong CauHinh chua tham so phan tich; None thi nap mac dinh.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh mac dinh khong hop le.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._so_dong_phan_tich: int = 0
        self._ket_qua_gan_nhat: dict[str, object] = {}

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh cua bo phan tich.

        Ngoai le:
            Khong co.
        """
        return self._cau_hinh

    @property
    def ket_qua_gan_nhat(self) -> dict[str, object]:
        """Tra ve ban sao ket qua tra loi cau hoi cua lan chay gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien ket qua phan tich.

        Ngoai le:
            Khong co.
        """
        return self._ket_qua_gan_nhat.copy()

    def __len__(self) -> int:
        """Tra ve so dong du lieu da duoc chuan bi o lan phan tich gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen so dong da phan tich.

        Ngoai le:
            Khong co.
        """
        return self._so_dong_phan_tich

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong BoPhanTich.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop va so dong da phan tich.

        Ngoai le:
            Khong co.
        """
        return f"BoPhanTich(so_dong_phan_tich={self._so_dong_phan_tich})"

    @staticmethod
    def tinh_chi_so(
        gia: np.ndarray,
        don_gia: np.ndarray,
        thu_nhap_thang: float,
        so_thang: int,
        dien_tich_chuan: float,
    ) -> dict[str, float]:
        """Tinh bo chi so kha nang tiep can tu mang gia va don gia cua mot nhom tin.

        Cong thuc: pir_tong_gia = median(P)/(12Y); thang_1m2 = median(P/A)/Y;
        pir_dien_tich_chuan = A_ref*median(P/A)/(12Y); suc_mua = 12Y/median(P/A).

        Tham so:
            gia: mang gia chao ban P (trieu dong).
            don_gia: mang don gia P/A (trieu dong/m2).
            thu_nhap_thang: Y, thu nhap binh quan dau nguoi mot thang (trieu dong).
            so_thang: so thang trong mot nam.
            dien_tich_chuan: A_ref (m2).

        Tra ve:
            Tu dien cac chi so (chua lam tron).

        Ngoai le:
            GiaTriKhongHopLeError: khi Y khong duong/khong huu han hoac mang rong.
        """
        if not np.isfinite(thu_nhap_thang) or thu_nhap_thang <= 0:
            raise GiaTriKhongHopLeError(f"Thu nhap thang phai duong, nhan: {thu_nhap_thang}")
        if gia.size == 0 or don_gia.size == 0:
            raise GiaTriKhongHopLeError("Khong the tinh chi so tren nhom rong.")
        thu_nhap_nam = thu_nhap_thang * so_thang
        p25, p50, p75 = np.percentile(gia, [25, 50, 75])
        dg25, dg50, dg75 = np.percentile(don_gia, [25, 50, 75])
        return {
            "gia_p25_trieu": float(p25),
            "gia_trung_vi_trieu": float(p50),
            "gia_p75_trieu": float(p75),
            "don_gia_p25_trieu_m2": float(dg25),
            "don_gia_trung_vi_trieu_m2": float(dg50),
            "don_gia_p75_trieu_m2": float(dg75),
            "thu_nhap_thang_trieu": float(thu_nhap_thang),
            "pir_tong_gia_p25_nam": float(p25 / thu_nhap_nam),
            "pir_tong_gia_nam": float(p50 / thu_nhap_nam),
            "pir_tong_gia_p75_nam": float(p75 / thu_nhap_nam),
            "thang_thu_nhap_1m2": float(dg50 / thu_nhap_thang),
            "pir_dien_tich_chuan_nam": float(dien_tich_chuan * dg50 / thu_nhap_nam),
            "suc_mua_m2_moi_nam": float(thu_nhap_nam / dg50),
        }

    def chuan_bi_du_lieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra dau vao va bo sung Don_Gia_Trieu_M2, Thu_Nhap_Thang_Trieu.

        Tham so:
            df: bang du lieu da lam sach va hop nhat thu nhap.

        Tra ve:
            Ban sao DataFrame co them cot don gia va thu nhap thang (trieu dong).

        Ngoai le:
            DuLieuRongError: khi bang rong hoac cot gia/thu nhap toan NaN.
            ThieuCotError: khi thieu cot bat buoc.
            GiaTriKhongHopLeError: khi dien tich hoac thu nhap <= 0 hoac vo han.
        """
        pt_cfg = self._cau_hinh["phan_tich"]
        cot_bq = pt_cfg["cot_thu_nhap_binh_quan"]
        cot_thieu = [c for c in (*self.COT_CO_BAN, cot_bq) if c not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu phan tich thieu cot bat buoc: {cot_thieu}")
        if df.empty:
            raise DuLieuRongError("Bang du lieu phan tich rong (0 dong).")
        for cot in ("Price", "Area", cot_bq):
            if df[cot].isna().all():
                raise DuLieuRongError(f"Cot '{cot}' chua toan gia tri thieu (NaN).")

        ban_sao = df.copy()
        dien_tich = ban_sao["Area"].to_numpy(dtype=float)
        thu_nhap = ban_sao[cot_bq].to_numpy(dtype=float)
        if np.any(~np.isfinite(dien_tich) | (dien_tich <= 0)):
            raise GiaTriKhongHopLeError("Cot 'Area' co gia tri <= 0, thieu hoac vo han.")
        if np.any(~np.isfinite(thu_nhap) | (thu_nhap <= 0)):
            raise GiaTriKhongHopLeError(f"Cot '{cot_bq}' co gia tri <= 0, thieu hoac vo han.")

        ban_sao["Don_Gia_Trieu_M2"] = ban_sao["Price"].to_numpy(dtype=float) / dien_tich
        ban_sao["Thu_Nhap_Thang_Trieu"] = thu_nhap / float(pt_cfg["he_so_quy_doi_trieu"])
        self._so_dong_phan_tich = len(ban_sao)
        return ban_sao

    def _chi_so_nhom(self, nhom: pd.DataFrame, thu_nhap_thang: float) -> dict[str, object]:
        """Tinh so tin va bo chi so cho mot nhom tin dang voi muc thu nhap cho truoc."""
        pt_cfg = self._cau_hinh["phan_tich"]
        dong: dict[str, object] = {
            "so_tin": int(len(nhom)),
            "du_mau": bool(len(nhom) >= int(pt_cfg["so_mau_toi_thieu"])),
            "dien_tich_trung_vi_m2": float(nhom["Area"].median()),
        }
        dong.update(
            self.tinh_chi_so(
                nhom["Price"].to_numpy(dtype=float),
                nhom["Don_Gia_Trieu_M2"].to_numpy(dtype=float),
                thu_nhap_thang,
                int(pt_cfg["so_thang_mot_nam"]),
                float(pt_cfg["dien_tich_chuan_m2"]),
            )
        )
        return dong

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so tin, phan vi gia/don gia va chi so nam thu nhap theo cac cot nhom.

        Khi nhom theo tu hai cot, moi to hop (cac cot dau da quan sat) x (muc cua cot cuoi)
        deu co mot dong; to hop khong co tin ghi so_tin = 0 va chi so de trong.

        Tham so:
            df: bang du lieu da lam sach va hop nhat thu nhap.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, kem so_tin, du_mau, P25/P50/P75 gia va don gia,
            pir_tong_gia_nam, thang_thu_nhap_1m2, pir_dien_tich_chuan_nam, suc_mua_m2_moi_nam.

        Ngoai le:
            ThieuCotError: khi `theo` rong hoac mot ten cot trong `theo` khong co trong df.
            DuLieuRongError: khi df rong hoac cot gia/thu nhap toan NaN.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot nhom `theo` khong duoc rong.")
        cot_thieu = [cot for cot in theo if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Cot nhom khong ton tai trong bang du lieu: {cot_thieu}")
        du_lieu = self.chuan_bi_du_lieu(df)

        nhom_theo_khoa = {
            (k if isinstance(k, tuple) else (k,)): g
            for k, g in du_lieu.groupby(theo, sort=True, dropna=False)
        }
        if len(theo) == 1:
            cac_khoa = sorted(nhom_theo_khoa)
        else:
            dau = sorted({k[:-1] for k in nhom_theo_khoa})
            cuoi = sorted(du_lieu[theo[-1]].dropna().unique().tolist())
            cac_khoa = [(*d, c) for d, c in itertools.product(dau, cuoi)]

        cac_dong: list[dict[str, object]] = []
        for khoa in cac_khoa:
            dong: dict[str, object] = dict(zip(theo, khoa, strict=True))
            nhom = nhom_theo_khoa.get(khoa)
            if nhom is None:
                dong.update({"so_tin": 0, "du_mau": False})
            else:
                y = float(nhom["Thu_Nhap_Thang_Trieu"].median())
                dong.update(self._chi_so_nhom(nhom, y))
            cac_dong.append(dong)
        return pd.DataFrame(cac_dong)

    def tong_hop_nhom_thu_nhap(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh chi so nam thu nhap theo loai hinh cho binh quan chung va 5 nhom thu nhap.

        Tham so:
            df: bang du lieu da hop nhat, co cot binh quan chung va 'Nhóm 1'..'Nhóm 5'.

        Tra ve:
            Bang dang dai: Property Type, nhom_thu_nhap, thu_nhap_thang_trieu, so_tin,
            pir_tong_gia_nam, thang_thu_nhap_1m2, pir_dien_tich_chuan_nam.

        Ngoai le:
            ThieuCotError: khi thieu cot nhom thu nhap.
            DuLieuRongError: khi bang du lieu rong.
            GiaTriKhongHopLeError: khi thu nhap mot nhom <= 0.
        """
        du_lieu = self.chuan_bi_du_lieu(df)
        pt_cfg = self._cau_hinh["phan_tich"]
        cac_cot = [pt_cfg["cot_thu_nhap_binh_quan"], *pt_cfg["cac_nhom_thu_nhap"]]
        thieu = [c for c in cac_cot if c not in du_lieu.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot nhom thu nhap: {thieu}")

        he_so = float(pt_cfg["he_so_quy_doi_trieu"])
        cac_dong: list[dict[str, object]] = []
        for loai_hinh, nhom in du_lieu.groupby("Property Type", sort=True):
            for cot in cac_cot:
                y = float(nhom[cot].median()) / he_so
                chi_so = self._chi_so_nhom(nhom, y)
                cac_dong.append({
                    "Property Type": loai_hinh,
                    "nhom_thu_nhap": cot,
                    "thu_nhap_thang_trieu": y,
                    "so_tin": chi_so["so_tin"],
                    "pir_tong_gia_nam": chi_so["pir_tong_gia_nam"],
                    "thang_thu_nhap_1m2": chi_so["thang_thu_nhap_1m2"],
                    "pir_dien_tich_chuan_nam": chi_so["pir_dien_tich_chuan_nam"],
                })
        return pd.DataFrame(cac_dong)

    def tong_hop_kich_ban_dien_tich(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh so nam thu nhap A*median(P/A)/(12Y) theo loai hinh cho cac kich ban dien tich.

        Tham so:
            df: bang du lieu da lam sach va hop nhat thu nhap.

        Tra ve:
            Bang theo loai hinh: so_tin, don_gia_trung_vi_trieu_m2 va cot nam_<A>m2.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
            DuLieuRongError: khi bang du lieu rong.
        """
        du_lieu = self.chuan_bi_du_lieu(df)
        pt_cfg = self._cau_hinh["phan_tich"]
        so_thang = int(pt_cfg["so_thang_mot_nam"])
        cac_dong: list[dict[str, object]] = []
        for loai_hinh, nhom in du_lieu.groupby("Property Type", sort=True):
            don_gia = float(nhom["Don_Gia_Trieu_M2"].median())
            thu_nhap_nam = float(nhom["Thu_Nhap_Thang_Trieu"].median()) * so_thang
            dong: dict[str, object] = {
                "Property Type": loai_hinh,
                "so_tin": int(len(nhom)),
                "don_gia_trung_vi_trieu_m2": don_gia,
            }
            for dien_tich in pt_cfg["cac_kich_ban_dien_tich_m2"]:
                dong[f"nam_{int(dien_tich)}m2"] = float(dien_tich) * don_gia / thu_nhap_nam
            cac_dong.append(dong)
        return pd.DataFrame(cac_dong)

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Rut ra cac con so tra loi cau hoi: theo loai hinh, khu vuc trong cung loai hinh,
        quan/huyen (cung loai hinh) va 5 nhom thu nhap.

        Tham so:
            df: bang du lieu sach da hop nhat thu nhap.

        Tra ve:
            Tu dien so/chuoi (lam tron 2 chu so de hien thi) cho ket_qua/tom_tat.json.

        Ngoai le:
            ThieuCotError: khi bang thieu cot bat buoc.
            DuLieuRongError: khi bang rong hoac cot gia/thu nhap toan NaN.
            GiaTriKhongHopLeError: khi thu nhap hoac dien tich khong hop le.
        """
        du_lieu = self.chuan_bi_du_lieu(df)
        pt_cfg = self._cau_hinh["phan_tich"]
        pv_cfg = self._cau_hinh["pham_vi_dia_ly"]
        ma_loai: dict[str, str] = pt_cfg["ma_loai_hinh"]
        ma_khu_vuc = {pv_cfg["khu_vuc_noi_thanh"]: "noi_thanh",
                      pv_cfg["khu_vuc_ngoai_thanh"]: "ngoai_thanh"}

        ket_qua: dict[str, object] = {
            "so_tin_phan_tich": int(len(du_lieu)),
            "thu_nhap_binh_quan_thang_trieu": round(
                float(du_lieu["Thu_Nhap_Thang_Trieu"].median()), 4
            ),
            "dien_tich_chuan_m2": float(pt_cfg["dien_tich_chuan_m2"]),
        }
        if "Nam_Thu_Nhap" in du_lieu.columns:
            ket_qua["nam_thu_nhap_tham_chieu"] = int(du_lieu["Nam_Thu_Nhap"].iloc[0])

        # 1. Theo loai hinh (khong gop dat voi nha o).
        for _, dong in self.tong_hop(du_lieu, ["Property Type"]).iterrows():
            ma = ma_loai.get(str(dong["Property Type"]))
            if ma is None:
                continue
            ket_qua[f"so_tin_{ma}"] = int(dong["so_tin"])
            ket_qua[f"gia_trung_vi_{ma}_trieu"] = round(float(dong["gia_trung_vi_trieu"]), 2)
            ket_qua[f"pir_tong_gia_{ma}_nam"] = round(float(dong["pir_tong_gia_nam"]), 2)
            ket_qua[f"thang_thu_nhap_1m2_{ma}"] = round(float(dong["thang_thu_nhap_1m2"]), 2)
            ket_qua[f"pir_dien_tich_chuan_{ma}_nam"] = round(
                float(dong["pir_dien_tich_chuan_nam"]), 2
            )

        # 2. Noi thanh / ngoai thanh trong cung loai hinh.
        bang_kv = self.tong_hop(du_lieu, ["Property Type", "Khu_Vuc"])
        for loai_hinh, nhom in bang_kv.groupby("Property Type", sort=True):
            ma = ma_loai.get(str(loai_hinh))
            if ma is None:
                continue
            du = nhom[nhom["du_mau"]].set_index("Khu_Vuc")
            for khu_vuc, hau_to in ma_khu_vuc.items():
                if khu_vuc in du.index:
                    ket_qua[f"pir_tong_gia_{ma}_{hau_to}_nam"] = round(
                        float(du.loc[khu_vuc, "pir_tong_gia_nam"]), 2
                    )
            if set(ma_khu_vuc) <= set(du.index):
                noi, ngoai = list(ma_khu_vuc)
                ket_qua[f"ty_so_don_gia_noi_tren_ngoai_thanh_{ma}"] = round(
                    float(du.loc[noi, "don_gia_trung_vi_trieu_m2"])
                    / float(du.loc[ngoai, "don_gia_trung_vi_trieu_m2"]),
                    2,
                )

        # 3. Xep hang quan/huyen theo don gia trong mot loai hinh, chi nhom du mau.
        loai_xh = pt_cfg["loai_hinh_xep_hang_quan_huyen"]
        ma_xh = ma_loai[loai_xh]
        con = du_lieu[du_lieu["Property Type"] == loai_xh]
        if not con.empty:
            bang_qh = self.tong_hop(con, ["Quan_Huyen"])
            bang_qh = bang_qh[bang_qh["du_mau"]].sort_values(
                "don_gia_trung_vi_trieu_m2", ascending=False
            )
            ket_qua[f"so_quan_huyen_du_mau_{ma_xh}"] = int(len(bang_qh))
            if len(bang_qh) >= 2:
                cao, thap = bang_qh.iloc[0], bang_qh.iloc[-1]
                ket_qua[f"quan_huyen_don_gia_cao_nhat_{ma_xh}"] = str(cao["Quan_Huyen"])
                ket_qua[f"don_gia_cao_nhat_{ma_xh}_trieu_m2"] = round(
                    float(cao["don_gia_trung_vi_trieu_m2"]), 2
                )
                ket_qua[f"quan_huyen_don_gia_thap_nhat_{ma_xh}"] = str(thap["Quan_Huyen"])
                ket_qua[f"don_gia_thap_nhat_{ma_xh}_trieu_m2"] = round(
                    float(thap["don_gia_trung_vi_trieu_m2"]), 2
                )
                ket_qua[f"ty_so_don_gia_quan_cao_tren_thap_{ma_xh}"] = round(
                    float(cao["don_gia_trung_vi_trieu_m2"])
                    / float(thap["don_gia_trung_vi_trieu_m2"]),
                    2,
                )

        # 4. Nam nhom thu nhap.
        cac_nhom = list(pt_cfg["cac_nhom_thu_nhap"])
        if all(c in du_lieu.columns for c in cac_nhom):
            bang_tn = self.tong_hop_nhom_thu_nhap(du_lieu)
            for loai_hinh in pt_cfg["loai_hinh_nha_o"]:
                ma = ma_loai[loai_hinh]
                con_tn = bang_tn[bang_tn["Property Type"] == loai_hinh].set_index(
                    "nhom_thu_nhap"
                )
                for chi_so, nhom_tn in enumerate((cac_nhom[0], cac_nhom[-1])):
                    if nhom_tn in con_tn.index:
                        hau_to = "thap_nhat" if chi_so == 0 else "cao_nhat"
                        ket_qua[f"pir_tong_gia_{ma}_nhom_{hau_to}_nam"] = round(
                            float(con_tn.loc[nhom_tn, "pir_tong_gia_nam"]), 2
                        )
            y_thap = float(du_lieu[cac_nhom[0]].median())
            y_cao = float(du_lieu[cac_nhom[-1]].median())
            ket_qua["ty_so_thu_nhap_nhom_cao_nhat_tren_thap_nhat"] = round(y_cao / y_thap, 2)

        self._ket_qua_gan_nhat = ket_qua
        logger.info("Hoan tat phan tich cau hoi: %d chi so", len(ket_qua))
        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach va hop nhat thu nhap.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta va chi so nam thu nhap.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
        DuLieuRongError: khi df rong hoac cot gia/thu nhap toan NaN.
    """
    return BoPhanTich().tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh cac con so chinh tra loi cau hoi phan tich.

    Tham so:
        df: bang du lieu da lam sach va hop nhat thu nhap.

    Tra ve:
        Tu dien cac con so va chuoi cho ket_qua/tom_tat.json.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
        DuLieuRongError: khi bang rong hoac cot bat buoc toan NaN.
        GiaTriKhongHopLeError: khi thu nhap hoac dien tich khong hop le.
    """
    return BoPhanTich().tra_loi_cau_hoi(df)
