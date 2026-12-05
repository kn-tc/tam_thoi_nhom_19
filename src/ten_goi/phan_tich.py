import logging
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuRongError, ThieuCotError

logger = logging.getLogger(__name__)


class BoPhanTich:
    """Lop tong hop thong ke mo ta theo don vi m2 va quy chuan dien tich nha o."""

    COT_CO_BAN = ("Price", "Area", "Property Type", "Quan_Huyen", "Khu_Vuc")

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo phan tich voi doi tuong cau hinh (quan he chua).

        Tham so:
            cau_hinh: doi tuong CauHinh chua tham so phan tich. Neu None se nap mac dinh.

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
        """Tra ve so dong du lieu da duoc phan tich gan nhat.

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
    def quy_doi_thu_nhap_nam(
        thu_nhap_thang_nghin: np.ndarray,
        so_thang: int = 12,
        he_so_trieu: float = 1000.0,
    ) -> np.ndarray:
        """Quy doi thu nhap thang (nghin VND) sang thu nhap nam (trieu VND) bang NumPy.

        Tham so:
            thu_nhap_thang_nghin: mang NumPy thu nhap binh quan thang (nghin VND).
            so_thang: so thang trong mot nam (mac dinh 12).
            he_so_trieu: he so doi tu nghin dong sang trieu dong (mac dinh 1000.0).

        Tra ve:
            Mang NumPy thu nhap nam tinh theo don vi trieu VND/nam.

        Ngoai le:
            Khong co.
        """
        mang = np.asarray(thu_nhap_thang_nghin, dtype=float)
        return (mang * float(so_thang)) / float(he_so_trieu)

    def chuan_bi_du_lieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra dau vao va bo sung cac cot chi so theo m2, 70m2 va tong gia.

        Tham so:
            df: bang du lieu da lam sach va hop nhat thu nhap.

        Tra ve:
            Ban sao DataFrame da co day du Don_Gia_Trieu_M2, Thang_Thu_Nhap_1M2,
            So_Nam_Dien_Tich_Chuan va So_Nam_Thu_Nhap.

        Ngoai le:
            DuLieuRongError: khi bang rong hoac cot gia/thu nhap toan NaN.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if df.empty:
            raise DuLieuRongError("Bang du lieu phan tich rong (0 dong).")

        cot_thieu = [cot for cot in self.COT_CO_BAN if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu phan tich thieu cot bat buoc: {cot_thieu}")

        if df["Price"].isna().all():
            raise DuLieuRongError("Cot 'Price' chua toan gia tri thieu (NaN).")

        ban_sao = df.copy()
        gia = ban_sao["Price"].to_numpy(dtype=float)
        dt = ban_sao["Area"].to_numpy(dtype=float)
        if "Don_Gia_Trieu_M2" not in ban_sao.columns:
            ban_sao["Don_Gia_Trieu_M2"] = np.round(np.divide(gia, dt), 2)
        don_gia = ban_sao["Don_Gia_Trieu_M2"].to_numpy(dtype=float)

        pt_cfg = self._cau_hinh["phan_tich"]
        so_thang = int(pt_cfg["so_thang_mot_nam"])
        he_so = float(pt_cfg["he_so_quy_doi_trieu"])
        dt_chuan = float(pt_cfg.get("dien_tich_chuan_m2", 60.0))

        if "Thu_Nhap_Nam_Trieu" not in ban_sao.columns:
            if "So_Nam_Thu_Nhap" in ban_sao.columns:
                so_nam_tam = ban_sao["So_Nam_Thu_Nhap"].to_numpy(dtype=float)
                thu_nhap_nam = np.divide(gia, so_nam_tam)
            else:
                cot_bq = pt_cfg["cot_thu_nhap_binh_quan"]
                if cot_bq not in ban_sao.columns:
                    raise ThieuCotError(
                        f"Bang du lieu thieu ca 'So_Nam_Thu_Nhap' lan '{cot_bq}'."
                    )
                if ban_sao[cot_bq].isna().all():
                    raise DuLieuRongError(f"Cot '{cot_bq}' chua toan gia tri thieu (NaN).")
                thu_nhap_nam = self.quy_doi_thu_nhap_nam(
                    ban_sao[cot_bq].to_numpy(dtype=float),
                    so_thang=so_thang,
                    he_so_trieu=he_so,
                )
            ban_sao["Thu_Nhap_Nam_Trieu"] = np.round(thu_nhap_nam, 2)

        thu_nhap_nam = ban_sao["Thu_Nhap_Nam_Trieu"].to_numpy(dtype=float)
        thu_nhap_thang = thu_nhap_nam / float(so_thang)
        if "Thu_Nhap_Thang_Trieu" not in ban_sao.columns:
            ban_sao["Thu_Nhap_Thang_Trieu"] = np.round(thu_nhap_thang, 4)

        if "So_Nam_Thu_Nhap" not in ban_sao.columns:
            ban_sao["So_Nam_Thu_Nhap"] = np.round(np.divide(gia, thu_nhap_nam), 2)
        if "Thang_Thu_Nhap_1M2" not in ban_sao.columns:
            ban_sao["Thang_Thu_Nhap_1M2"] = np.round(
                np.divide(don_gia, thu_nhap_thang), 2
            )
        if "So_Nam_Dien_Tich_Chuan" not in ban_sao.columns:
            ban_sao["So_Nam_Dien_Tich_Chuan"] = np.round(
                np.divide(don_gia * dt_chuan, thu_nhap_nam), 2
            )

        if ban_sao["Thang_Thu_Nhap_1M2"].isna().all():
            raise DuLieuRongError("Cot 'Thang_Thu_Nhap_1M2' chua toan gia tri thieu (NaN).")

        self._so_dong_phan_tich = len(ban_sao)
        return ban_sao

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop thong ke mo ta theo don vi m2, quy chuan 70m2 va tong gia.

        Tham so:
            df: bang du lieu da lam sach va hop nhat thu nhap.
            theo: danh sach ten cot dung de gom nhom (VD: ['Khu_Vuc', 'Property Type']).

        Tra ve:
            Bang tong hop gom: so_tin, don_gia_trung_vi_trieu_m2, thang_thu_nhap_1m2,
            so_m2_moi_nam, so_nam_chuan_70m2, gia_trung_vi_trieu va so_nam_trung_vi.

        Ngoai le:
            ThieuCotError: khi `theo` rong hoac mot ten cot trong `theo` khong co trong df.
            DuLieuRongError: khi df rong hoac cot gia/so nam toan NaN.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot gom nhom `theo` khong duoc rong.")
        cot_thieu_nhom = [cot for cot in theo if cot not in df.columns]
        if cot_thieu_nhom:
            raise ThieuCotError(
                f"Cot gom nhom khong ton tai trong bang du lieu: {cot_thieu_nhom}"
            )

        du_lieu = self.chuan_bi_du_lieu(df)
        cac_dong: list[dict[str, object]] = []

        for khoa, nhom in du_lieu.groupby(theo, dropna=False, sort=True):
            gia = nhom["Price"].dropna().to_numpy(dtype=float)
            don_gia = nhom["Don_Gia_Trieu_M2"].dropna().to_numpy(dtype=float)
            thang_1m2 = nhom["Thang_Thu_Nhap_1M2"].dropna().to_numpy(dtype=float)
            so_nam_chuan = nhom["So_Nam_Dien_Tich_Chuan"].dropna().to_numpy(dtype=float)
            so_nam = nhom["So_Nam_Thu_Nhap"].dropna().to_numpy(dtype=float)
            tn_nam = float(np.median(nhom["Thu_Nhap_Nam_Trieu"].dropna().to_numpy(dtype=float)))
            if len(gia) == 0 or len(thang_1m2) == 0:
                continue

            dg_tv = float(np.median(don_gia))
            gia_tri_khoa = khoa if isinstance(khoa, tuple) else (khoa,)
            dong: dict[str, object] = {
                cot: val for cot, val in zip(theo, gia_tri_khoa, strict=True)
            }
            dong.update(
                {
                    "so_tin": int(len(thang_1m2)),
                    "don_gia_trung_vi_trieu_m2": round(dg_tv, 2),
                    "don_gia_p25_trieu_m2": round(float(np.percentile(don_gia, 25)), 2),
                    "don_gia_p75_trieu_m2": round(float(np.percentile(don_gia, 75)), 2),
                    "thang_thu_nhap_1m2": round(float(np.median(thang_1m2)), 2),
                    "thang_1m2_p25": round(float(np.percentile(thang_1m2, 25)), 2),
                    "thang_1m2_p75": round(float(np.percentile(thang_1m2, 75)), 2),
                    "so_m2_moi_nam": round(tn_nam / dg_tv, 2) if dg_tv > 0 else 0.0,
                    "so_nam_dien_tich_chuan": round(float(np.median(so_nam_chuan)), 2),
                    "gia_trung_vi_trieu": round(float(np.median(gia)), 2),
                    "gia_trung_binh_trieu": round(float(np.mean(gia)), 2),
                    "so_nam_trung_vi": round(float(np.median(so_nam)), 2),
                    "so_nam_p25": round(float(np.percentile(so_nam, 25)), 2),
                    "so_nam_p75": round(float(np.percentile(so_nam, 75)), 2),
                }
            )
            cac_dong.append(dong)

        bang_kq = pd.DataFrame(cac_dong)
        if not bang_kq.empty:
            bang_kq = bang_kq.sort_values(
                by=["thang_thu_nhap_1m2", "so_tin"], ascending=[False, False]
            ).reset_index(drop=True)
        return bang_kq

    def tong_hop_5_nhom_thu_nhap(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh so thang thu nhap cho 1m2 theo 5 nhom thu nhap GSO va tung loai hinh.

        Tham so:
            df: bang du lieu da hop nhat co cac cot 'Bình quân chung' va 'Nhóm 1'..'Nhóm 5'.

        Tra ve:
            Bang tong hop gom: loai_hinh, so_tin, don_gia_trung_vi_trieu_m2, so thang
            thu nhap cho 1m2 cua tung nhom va so nam quy chuan 70m2 cho Binh quan chung.

        Ngoai le:
            ThieuCotError: khi thieu cot nhom thu nhap.
            DuLieuRongError: khi bang du lieu rong.
        """
        du_lieu = self.chuan_bi_du_lieu(df)
        pt_cfg = self._cau_hinh["phan_tich"]
        cot_bq = pt_cfg["cot_thu_nhap_binh_quan"]
        cac_nhom = list(pt_cfg["cac_nhom_thu_nhap"])
        tat_ca_cot_tn = [cot_bq] + cac_nhom

        thieu = [c for c in tat_ca_cot_tn if c not in du_lieu.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot nhom thu nhap: {thieu}")

        so_thang = int(pt_cfg["so_thang_mot_nam"])
        he_so = float(pt_cfg["he_so_quy_doi_trieu"])
        dt_chuan = float(pt_cfg.get("dien_tich_chuan_m2", 60.0))

        ket_qua_dong: list[dict[str, object]] = []
        for loai_hinh, nhom_df in du_lieu.groupby("Property Type", sort=True):
            dg_tv = float(np.median(nhom_df["Don_Gia_Trieu_M2"].to_numpy(dtype=float)))
            dong: dict[str, object] = {
                "Property Type": str(loai_hinh),
                "so_tin": int(len(nhom_df)),
                "don_gia_trung_vi_trieu_m2": round(dg_tv, 2),
            }
            for cot in tat_ca_cot_tn:
                tn_thang_trieu = (
                    float(np.median(nhom_df[cot].dropna().to_numpy(dtype=float))) / he_so
                )
                dong[f"thang_1m2_{cot}"] = (
                    round(dg_tv / tn_thang_trieu, 2) if tn_thang_trieu > 0 else 0.0
                )
                tn_nam_trieu = tn_thang_trieu * float(so_thang)
                dong[f"so_nam_chuan_{cot}"] = (
                    round((dg_tv * dt_chuan) / tn_nam_trieu, 2) if tn_nam_trieu > 0 else 0.0
                )

            n1 = float(dong.get("thang_1m2_Nhóm 1", 0.0))
            n5 = float(dong.get("thang_1m2_Nhóm 5", 0.0))
            dong["ty_so_nhom1_tren_nhom5"] = round(n1 / n5, 2) if n5 > 0 else 0.0
            ket_qua_dong.append(dong)

        return (
            pd.DataFrame(ket_qua_dong)
            .sort_values("thang_1m2_Bình quân chung", ascending=False)
            .reset_index(drop=True)
        )

    def tong_hop_cac_muc_dien_tich(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh so nam thu nhap cho 4 muc dien tich tham chieu (25, 36, 50, 80 m2).

        Tham so:
            df: bang du lieu da hop nhat co Don_Gia_Trieu_M2 va Thu_Nhap_Nam_Trieu.

        Tra ve:
            Bang tong hop theo tung nhom (Toan TP.HCM, 3 loai hinh, Noi/Ngoai thanh)
            kem cac cot so nam ung voi tung muc dien tich trong cau_hinh.yaml.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
            DuLieuRongError: khi bang du lieu rong.
        """
        du_lieu = self.chuan_bi_du_lieu(df)
        pt_cfg = self._cau_hinh["phan_tich"]
        cac_muc = [int(m) for m in pt_cfg.get("cac_muc_dien_tich_minh_hoa", [25, 36, 50, 80])]
        tn_nam = float(np.median(du_lieu["Thu_Nhap_Nam_Trieu"].to_numpy(dtype=float)))

        cac_nhom_tinh: list[tuple[str, pd.DataFrame]] = [("Toàn TP.HCM", du_lieu)]
        for lh in self._cau_hinh["lam_sach"]["loai_hinh_phan_tich"]:
            sub = du_lieu[du_lieu["Property Type"] == lh]
            if not sub.empty:
                cac_nhom_tinh.append((lh, sub))
        for kv in ("Nội thành", "Ngoại thành"):
            sub = du_lieu[du_lieu["Khu_Vuc"] == kv]
            if not sub.empty:
                cac_nhom_tinh.append((kv, sub))

        dong_kq: list[dict[str, object]] = []
        for ten_nhom, sub_df in cac_nhom_tinh:
            dg_tv = float(np.median(sub_df["Don_Gia_Trieu_M2"].to_numpy(dtype=float)))
            thang_tv = float(np.median(sub_df["Thang_Thu_Nhap_1M2"].to_numpy(dtype=float)))
            dong: dict[str, object] = {
                "nhom": ten_nhom,
                "so_tin": int(len(sub_df)),
                "don_gia_trung_vi_trieu_m2": round(dg_tv, 2),
                "thang_thu_nhap_1m2": round(thang_tv, 2),
            }
            for m2 in cac_muc:
                dong[f"so_nam_{m2}m2"] = round((dg_tv * float(m2)) / tn_nam, 2)
            dong_kq.append(dong)

        return pd.DataFrame(dong_kq)

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Rut ra cac con so chinh (theo m2, dien tich chuan va tong gia) tra loi cau hoi.

        Tham so:
            df: bang du lieu sach da hop nhat thu nhap.

        Tra ve:
            Tu dien cac chi so chinh (so va chuoi) de ghi vao ket_qua/tom_tat.json.

        Ngoai le:
            ThieuCotError: khi bang thieu cot bat buoc.
            DuLieuRongError: khi bang rong hoac cot gia/so nam toan NaN.
        """
        du_lieu = self.chuan_bi_du_lieu(df)
        don_gia_mang = du_lieu["Don_Gia_Trieu_M2"].to_numpy(dtype=float)
        thang_1m2_mang = du_lieu["Thang_Thu_Nhap_1M2"].to_numpy(dtype=float)
        so_nam_chuan_mang = du_lieu["So_Nam_Dien_Tich_Chuan"].to_numpy(dtype=float)
        tn_nam = float(np.median(du_lieu["Thu_Nhap_Nam_Trieu"].to_numpy(dtype=float)))
        tn_thang = float(np.median(du_lieu["Thu_Nhap_Thang_Trieu"].to_numpy(dtype=float)))
        dg_tv = float(np.median(don_gia_mang))
        dt_chuan = float(self._cau_hinh["phan_tich"].get("dien_tich_chuan_m2", 60.0))

        ket_qua: dict[str, object] = {
            "so_tin_phan_tich": int(len(du_lieu)),
            "dien_tich_chuan_m2": dt_chuan,
            "thu_nhap_binh_quan_thang_trieu": round(tn_thang, 2),
            "thu_nhap_binh_quan_nam_trieu": round(tn_nam, 2),
            "don_gia_trung_vi_toan_tp_trieu_m2": round(dg_tv, 2),
            "thang_thu_nhap_1m2_toan_tp": round(float(np.median(thang_1m2_mang)), 2),
            "so_m2_moi_nam_toan_tp": round(tn_nam / dg_tv, 2) if dg_tv > 0 else 0.0,
            "so_nam_dien_tich_chuan_toan_tp": round(float(np.median(so_nam_chuan_mang)), 2),
            "so_nam_dien_tich_chuan_p25": round(float(np.percentile(so_nam_chuan_mang, 25)), 2),
            "so_nam_dien_tich_chuan_p75": round(float(np.percentile(so_nam_chuan_mang, 75)), 2),
        }

        # 1. Theo loai hinh nha o
        bang_loai = self.tong_hop(du_lieu, ["Property Type"])
        anh_xa_loai = {
            "Căn hộ chung cư": "can_ho_chung_cu",
            "Nhà riêng": "nha_rieng",
            "Đất": "dat",
        }
        for _, dong in bang_loai.iterrows():
            ten_loai = str(dong["Property Type"])
            if ten_loai in anh_xa_loai:
                hau_to = anh_xa_loai[ten_loai]
                ket_qua[f"thang_1m2_{hau_to}"] = float(dong["thang_thu_nhap_1m2"])
                ket_qua[f"so_nam_chuan_{hau_to}"] = float(dong["so_nam_dien_tich_chuan"])

        # 2. Theo khu vuc Noi thanh / Ngoai thanh
        bang_kv = self.tong_hop(du_lieu, ["Khu_Vuc"])
        kv_thang = {
            str(r["Khu_Vuc"]): float(r["thang_thu_nhap_1m2"]) for _, r in bang_kv.iterrows()
        }
        kv_chuan = {
            str(r["Khu_Vuc"]): float(r["so_nam_dien_tich_chuan"]) for _, r in bang_kv.iterrows()
        }
        if "Nội thành" in kv_thang:
            ket_qua["thang_1m2_noi_thanh"] = kv_thang["Nội thành"]
            ket_qua["so_nam_chuan_noi_thanh"] = kv_chuan["Nội thành"]
        if "Ngoại thành" in kv_thang:
            ket_qua["thang_1m2_ngoai_thanh"] = kv_thang["Ngoại thành"]
            ket_qua["so_nam_chuan_ngoai_thanh"] = kv_chuan["Ngoại thành"]
        if (
            "Nội thành" in kv_thang
            and "Ngoại thành" in kv_thang
            and kv_thang["Ngoại thành"] > 0
        ):
            ket_qua["ty_so_noi_thanh_tren_ngoai_thanh"] = round(
                kv_thang["Nội thành"] / kv_thang["Ngoại thành"], 2
            )

        # 3. Theo Quan/Huyen (xep hang theo don gia m2 va dien tich chuan)
        bang_qh = self.tong_hop(du_lieu, ["Quan_Huyen"])
        nguong_mau = int(self._cau_hinh["phan_tich"]["so_mau_toi_thieu_quan_huyen"])
        bang_qh_du_mau = bang_qh[bang_qh["so_tin"] >= nguong_mau]
        bang_xep_hang = bang_qh_du_mau if not bang_qh_du_mau.empty else bang_qh
        if not bang_xep_hang.empty:
            cao_nhat = bang_xep_hang.iloc[0]
            thap_nhat = bang_xep_hang.iloc[-1]
            ket_qua["quan_huyen_cao_nhat"] = str(cao_nhat["Quan_Huyen"])
            ket_qua["thang_1m2_quan_huyen_cao_nhat"] = float(cao_nhat["thang_thu_nhap_1m2"])
            ket_qua["so_nam_chuan_quan_huyen_cao_nhat"] = float(
                cao_nhat["so_nam_dien_tich_chuan"]
            )
            ket_qua["quan_huyen_thap_nhat"] = str(thap_nhat["Quan_Huyen"])
            ket_qua["thang_1m2_quan_huyen_thap_nhat"] = float(thap_nhat["thang_thu_nhap_1m2"])
            ket_qua["so_nam_chuan_quan_huyen_thap_nhat"] = float(
                thap_nhat["so_nam_dien_tich_chuan"]
            )
            if float(thap_nhat["thang_thu_nhap_1m2"]) > 0:
                ket_qua["ty_so_quan_cao_tren_thap"] = round(
                    float(cao_nhat["thang_thu_nhap_1m2"])
                    / float(thap_nhat["thang_thu_nhap_1m2"]),
                    2,
                )

        # 4. Theo 5 nhom thu nhap
        cot_nhom = list(self._cau_hinh["phan_tich"]["cac_nhom_thu_nhap"])
        if all(c in du_lieu.columns for c in cot_nhom):
            bang_5n = self.tong_hop_5_nhom_thu_nhap(du_lieu)
            dong_ch = bang_5n[bang_5n["Property Type"] == "Căn hộ chung cư"]
            muc_chinh = dong_ch.iloc[0] if not dong_ch.empty else bang_5n.iloc[0]
            ket_qua["thang_1m2_nhom_1_can_ho"] = float(muc_chinh["thang_1m2_Nhóm 1"])
            ket_qua["thang_1m2_nhom_5_can_ho"] = float(muc_chinh["thang_1m2_Nhóm 5"])
            ket_qua["so_nam_chuan_nhom_1_can_ho"] = float(muc_chinh["so_nam_chuan_Nhóm 1"])
            ket_qua["so_nam_chuan_nhom_5_can_ho"] = float(muc_chinh["so_nam_chuan_Nhóm 5"])
            ket_qua["ty_so_nhom_1_tren_nhom_5"] = float(muc_chinh["ty_so_nhom1_tren_nhom5"])

        self._ket_qua_gan_nhat = ket_qua
        logger.info("Hoan tat phan tich cau hoi: %s", ket_qua)
        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Ham cong khai tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.
        theo: danh sach ten cot dung de gom nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom kem cac cot thong ke mo ta.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
        DuLieuRongError: khi df rong hoac cot gia/so nam toan NaN.
    """
    bo_phan_tich = BoPhanTich()
    return bo_phan_tich.tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Ham cong khai tinh cac chi so chinh tra loi cau hoi phan tich.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.

    Tra ve:
        Tu dien cac so lieu chinh (con so va chuoi) cho tom_tat.json va bao cao.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
        DuLieuRongError: khi bang rong hoac cot bat buoc toan NaN.
    """
    bo_phan_tich = BoPhanTich()
    return bo_phan_tich.tra_loi_cau_hoi(df)
