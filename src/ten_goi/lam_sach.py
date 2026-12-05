import logging
from pathlib import Path
import re
import unicodedata
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuRongError, ThieuCotError

logger = logging.getLogger(__name__)


class BoLamSachBatDongSan:
    """Lop lam sach bat bien bang du lieu bat dong san theo tham so cau hinh."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo lam sach voi doi tuong cau hinh (quan he chua).

        Tham so:
            cau_hinh: doi tuong CauHinh chua nguong loc va quy tac chuan hoa.
                Neu bo trong se nap tu cau_hinh.yaml mac dinh.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh mac dinh khong hop le.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._thong_ke: dict[str, int] = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }
        self._chi_tiet_loai: dict[str, int] = {}
        self._so_dong_sau: int = 0
        self._bang_quan, self._bang_phuong = self._nap_bang_anh_xa_khu_vuc()

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh cua bo lam sach.

        Ngoai le:
            Khong co.
        """
        return self._cau_hinh

    @property
    def thong_ke(self) -> dict[str, int]:
        """Tra ve ban sao thong ke 4 loai khuyet tat da xu ly.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            Khong co.
        """
        return self._thong_ke.copy()

    @property
    def chi_tiet_loai(self) -> dict[str, int]:
        """Tra ve chi tiet so dong bi loai theo tung nguyen nhan de ghi nhat ky.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien anh xa ten nguyen nhan sang so dong bi loai.

        Ngoai le:
            Khong co.
        """
        return self._chi_tiet_loai.copy()

    def __len__(self) -> int:
        """Tra ve so dong sach cua lan xu ly gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen la so dong sau khi lam sach.

        Ngoai le:
            Khong co.
        """
        return self._so_dong_sau

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong BoLamSachBatDongSan.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien trang thai bo lam sach.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoLamSachBatDongSan(so_dong_sach={self._so_dong_sau}, "
            f"so_phuong_tra_cuu={len(self._bang_phuong)})"
        )

    @staticmethod
    def chuan_hoa_chuoi_dia_chi(gia_tri: object) -> str:
        """Chuan hoa Unicode NFC, dau thanh kieu moi va khoang trang cho chuoi dia chi.

        Tham so:
            gia_tri: gia tri o dia chi tho trong cot Location.

        Tra ve:
            Chuoi dia chi da chuan hoa NFC va gon khoang trang.

        Ngoai le:
            Khong co.
        """
        if not isinstance(gia_tri, str):
            return ""
        chuoi = unicodedata.normalize("NFC", gia_tri).strip()
        thay_the = {
            "hoà": "hòa",
            "Hoà": "Hòa",
            "HOÀ": "HÒA",
            "hoá": "hóa",
            "Hoá": "Hóa",
            "toà": "tòa",
            "Toà": "Tòa",
            "tuỳ": "tùy",
            "quỳ": "quỳ",
        }
        for cu, moi in thay_the.items():
            chuoi = chuoi.replace(cu, moi)
        return re.sub(r"\s+", " ", chuoi)

    def _nap_bang_anh_xa_khu_vuc(
        self,
    ) -> tuple[dict[str, tuple[str, str]], dict[str, tuple[str, str]]]:
        """Nap bang tra cuu Quan/Huyen va Phuong/Xa sang (Quan_Huyen, Khu_Vuc)."""
        bang_quan: dict[str, tuple[str, str]] = {}
        bang_phuong: dict[str, tuple[str, str]] = {}

        # Khoi tao truoc tu cau_hinh.yaml de chay doc lap ngay ca khi khong co data/
        lam_sach_cfg = self._cau_hinh["lam_sach"]
        for q in lam_sach_cfg.get("quan_noi_thanh", []):
            bang_quan[q.lower()] = (q, "Nội thành")
        for h in lam_sach_cfg.get("huyen_ngoai_thanh", []):
            bang_quan[h.lower()] = (h, "Ngoại thành")
        for bien_the in (
            "quận 2",
            "quận 9",
            "quận thủ đức",
            "quận thủ đức (cũ)",
            "thành phố thủ đức",
            "tp. thủ đức",
            "tp thủ đức",
        ):
            bang_quan[bien_the] = ("TP. Thủ Đức", "Nội thành")

        duong_dan_rel = self._cau_hinh.lay_duong_dan("external_khu_vuc")
        ung_vien = [
            duong_dan_rel,
            Path(__file__).resolve().parents[2] / duong_dan_rel,
        ]
        tep_tra_cuu = next((p for p in ung_vien if p.exists()), None)
        if tep_tra_cuu is not None:
            df_map = pd.read_csv(tep_tra_cuu, encoding="utf-8")
            for dong in df_map.itertuples(index=False):
                khoa = self.chuan_hoa_chuoi_dia_chi(str(dong.don_vi_tra_cuu)).lower()
                cap_gia_tri = (str(dong.quan_huyen).strip(), str(dong.khu_vuc).strip())
                if str(dong.loai_tra_cuu).strip() == "quan_huyen":
                    bang_quan[khoa] = cap_gia_tri
                else:
                    bang_phuong[khoa] = cap_gia_tri

        return bang_quan, bang_phuong

    def tach_quan_huyen_va_khu_vuc(self, dia_chi: object) -> tuple[str, str]:
        """Tach Quan/Huyen va phan nhom Noi thanh / Ngoai thanh tu chuoi Location.

        Quet tung thanh phan phan cach boi dau phay tu phai sang trai de tranh
        nhan nham ten duong (VD: 'Duong Ba Huyen Thanh Quan') thanh ten huyen.

        Tham so:
            dia_chi: chuoi dia chi da chuan hoa trong cot Location.

        Tra ve:
            Bo hai chuoi (Quan_Huyen, Khu_Vuc). Tra ve ('Ngoai dia ban', 'Khong xac dinh')
            neu khong thuoc dia ban TP.HCM.

        Ngoai le:
            Khong co.
        """
        chuoi = self.chuan_hoa_chuoi_dia_chi(dia_chi)
        if not chuoi:
            return ("Ngoai dia ban", "Khong xac dinh")

        cac_phan = [p.strip(" ()") for p in chuoi.split(",") if p.strip(" ()")]
        if not cac_phan:
            return ("Ngoai dia ban", "Khong xac dinh")

        # Loai bo tin thuoc tinh thanh khac lot vao du lieu (VD: Ha Noi)
        phan_cuoi_thuong = cac_phan[-1].lower()
        if "hồ chí minh" not in phan_cuoi_thuong and "ho chi minh" not in phan_cuoi_thuong:
            if any(
                tinh in phan_cuoi_thuong
                for tinh in ("hà nội", "đồng nai", "long an", "tây ninh", "hải phòng")
            ):
                return ("Ngoai dia ban", "Khong xac dinh")

        # Tang 1: Tim Quan / Huyen / TP. Thu Duc tu phai sang trai
        for phan in reversed(cac_phan):
            khoa = phan.lower()
            if khoa in self._bang_quan:
                return self._bang_quan[khoa]
            if re.match(r"^(quận|huyện|thành phố|tp\.?)\s+", khoa):
                chuan = re.sub(r"\s+", " ", khoa)
                if chuan in self._bang_quan:
                    return self._bang_quan[chuan]

        # Tang 2: Tim Phuong / Xa / Thi tran / Dac khu trong bang tra cuu sau sap nhap 2025
        for phan in reversed(cac_phan):
            khoa = re.sub(r"\s+", " ", phan.lower())
            if khoa in self._bang_phuong:
                return self._bang_phuong[khoa]

        return ("Ngoai dia ban", "Khong xac dinh")

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra cot bat buoc, bang rong va cot toan gia tri thieu.

        Tham so:
            df: bang du lieu tho dau vao.

        Tra ve:
            None.

        Ngoai le:
            ThieuCotError: khi thieu it nhat mot cot bat buoc.
            DuLieuRongError: khi bang rong (0 dong) hoac cot cot loi toan NaN.
        """
        lam_sach_cfg = self._cau_hinh["lam_sach"]
        cot_bat_buoc = lam_sach_cfg["cot_bat_buoc"]
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {cot_thieu}")

        if df.empty:
            raise DuLieuRongError("Bang du lieu dau vao rong (0 dong).")

        for cot in lam_sach_cfg["cot_khong_thieu"]:
            if cot in df.columns and df[cot].isna().all():
                raise DuLieuRongError(
                    f"Cot bat buoc '{cot}' chua toan gia tri thieu (NaN)."
                )

    def _loc_theo_nguong_outlier(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Ap dung bo nguong outlier Phuong an B theo tung loai hinh trong cau_hinh.yaml."""
        nguong_map = self._cau_hinh["lam_sach"]["nguong_outlier"]
        hop_le = pd.Series(True, index=df.index)

        for loai_hinh, tham_so in nguong_map.items():
            mat_na_loai = df["Property Type"] == loai_hinh
            if not mat_na_loai.any():
                continue
            dieu_kien = (
                df["Price"].between(tham_so["gia_min"], tham_so["gia_max"])
                & df["Area"].between(tham_so["dien_tich_min"], tham_so["dien_tich_max"])
                & df["Don_Gia_Trieu_M2"].between(
                    tham_so["don_gia_min"], tham_so["don_gia_max"]
                )
            )
            hop_le = hop_le & (~mat_na_loai | dieu_kien)

        so_bi_loai = int((~hop_le).sum())
        return df.loc[hop_le].copy(), so_bi_loai

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien quy trinh lam sach bat bien cho bang du lieu bat dong san.

        Tham so:
            df: bang du lieu tho ban dau (khong bi thay doi sau khi goi ham).

        Tra ve:
            Bang du lieu moi da lam sach, co them cot Quan_Huyen, Khu_Vuc va
            Don_Gia_Trieu_M2.

        Ngoai le:
            ThieuCotError: khi bang thieu cot bat buoc.
            DuLieuRongError: khi bang rong hoac cot cot loi toan NaN.
        """
        self.kiem_tra_dau_vao(df)
        lam_sach_cfg = self._cau_hinh["lam_sach"]
        sach = df.copy(deep=True)
        so_dong_dau = len(sach)
        chi_tiet: dict[str, int] = {"so_dong_vao": so_dong_dau}

        # 1. Xu ly gia tri thieu o cac cot cot loi
        cot_khong_thieu = lam_sach_cfg["cot_khong_thieu"]
        so_o_thieu = int(sach[cot_khong_thieu].isna().sum().sum())
        truoc_thieu = len(sach)
        sach = sach.dropna(subset=cot_khong_thieu).copy()
        chi_tiet["loai_gia_tri_thieu"] = truoc_thieu - len(sach)

        # 2. Chuan hoa danh muc (Province, Property Type, Location Unicode NFC)
        anh_xa_tinh = lam_sach_cfg["anh_xa_tinh"]
        tinh_goc = sach["Province"].astype(str)
        tinh_moi = tinh_goc.str.strip().str.lower().map(anh_xa_tinh).fillna(tinh_goc.str.strip())
        so_doi_tinh = int((tinh_goc != tinh_moi).sum())
        sach["Province"] = tinh_moi

        anh_xa_loai = lam_sach_cfg["anh_xa_loai_hinh"]
        loai_goc = sach["Property Type"].astype(str)
        loai_moi = (
            loai_goc.str.strip()
            .str.lower()
            .map(anh_xa_loai)
            .fillna(loai_goc.str.strip())
        )
        so_doi_loai = int((loai_goc != loai_moi).sum())
        sach["Property Type"] = loai_moi

        loc_goc = sach["Location"].astype(str)
        loc_moi = loc_goc.apply(self.chuan_hoa_chuoi_dia_chi)
        so_doi_loc = int((loc_goc != loc_moi).sum())
        sach["Location"] = loc_moi

        # Loc theo 3 loai hinh thuoc pham vi nghien cuu (Can ho, Nha rieng, Dat)
        loai_cho_phep = set(lam_sach_cfg["loai_hinh_phan_tich"])
        truoc_loc_loai = len(sach)
        sach = sach[sach["Property Type"].isin(loai_cho_phep)].copy()
        chi_tiet["loai_phi_nha_o"] = truoc_loc_loai - len(sach)

        # 3. Xu ly kieu du lieu sai, gia tri <= 0, sai ngay va outlier Phuong an B
        gia_so = pd.to_numeric(sach["Price"], errors="coerce")
        dt_so = pd.to_numeric(sach["Area"], errors="coerce")
        ngay_chuyen = pd.to_datetime(
            sach["Last Updated Date"],
            format=lam_sach_cfg["dinh_dang_ngay"],
            errors="coerce",
        )
        mat_na_sai_co_ban = (
            gia_so.isna() | dt_so.isna() | (gia_so <= 0) | (dt_so <= 0) | ngay_chuyen.isna()
        )
        loi_co_ban = int(mat_na_sai_co_ban.sum())
        sach["Price"] = gia_so
        sach["Area"] = dt_so
        sach["Last Updated Date"] = ngay_chuyen
        sach = sach.loc[~mat_na_sai_co_ban].copy()
        chi_tiet["loai_gia_dt_am_hoac_sai_ngay"] = loi_co_ban

        sach["Don_Gia_Trieu_M2"] = np.round(sach["Price"] / sach["Area"], 2)
        sach, loi_outlier = self._loc_theo_nguong_outlier(sach)
        chi_tiet["loai_outlier_nguong"] = loi_outlier

        # 4. Xu ly ban ghi trung (Listing ID va noi dung tin dang)
        id_so = pd.to_numeric(sach["Listing ID"], errors="coerce")
        sach["Listing ID"] = np.where(
            id_so.notna(),
            id_so.fillna(0).astype("int64").astype(str),
            sach["Listing ID"].astype(str).str.strip(),
        )
        truoc_trung = len(sach)
        sach = sach.drop_duplicates(subset=["Listing ID"], keep="first")
        cot_trung = ["Price", "Area", "Location", "Property Type", "Last Updated Date"]
        if "Title" in sach.columns:
            cot_trung = ["Title"] + cot_trung
        sach = sach.drop_duplicates(subset=cot_trung, keep="first")
        so_trung = truoc_trung - len(sach)
        chi_tiet["loai_ban_ghi_trung"] = so_trung

        # 5. Tach Quan_Huyen va phan nhom Khu_Vuc (Noi thanh / Ngoai thanh)
        ket_qua_dia_ban = sach["Location"].apply(self.tach_quan_huyen_va_khu_vuc)
        sach["Quan_Huyen"] = [cap[0] for cap in ket_qua_dia_ban]
        sach["Khu_Vuc"] = [cap[1] for cap in ket_qua_dia_ban]

        truoc_dia_ban = len(sach)
        sach = sach[sach["Khu_Vuc"] != "Khong xac dinh"].copy()
        chi_tiet["loai_ngoai_dia_ban_tphcm"] = truoc_dia_ban - len(sach)
        chi_tiet["so_dong_ra"] = len(sach)

        self._thong_ke = {
            "gia_tri_thieu": so_o_thieu,
            "ban_ghi_trung": so_trung,
            "kieu_sai": loi_co_ban + loi_outlier,
            "danh_muc_chuan_hoa": so_doi_tinh + so_doi_loai + so_doi_loc,
        }
        self._chi_tiet_loai = chi_tiet
        self._so_dong_sau = len(sach)

        logger.info(
            "Lam sach BDS: vao=%d, ra=%d, chi_tiet=%s",
            so_dong_dau,
            self._so_dong_sau,
            chi_tiet,
        )
        return sach.reset_index(drop=True)


class BoHopNhatDuLieu:
    """Lop lam sach du lieu thu nhap GSO va hop nhat nhieu nguon theo khoa."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo hop nhat du lieu voi doi tuong cau hinh (quan he chua).

        Tham so:
            cau_hinh: doi tuong CauHinh cua du an.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh mac dinh khong hop le.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._so_dong_khong_khop: int = 0

    @property
    def so_dong_khong_khop(self) -> int:
        """Tra ve so dong khong khop khoa trong lan hop nhat gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen so dong khong tim thay khoa tuong ung.

        Ngoai le:
            Khong co.
        """
        return self._so_dong_khong_khop

    @staticmethod
    def chuan_hoa_nam(
        gia_tri: object, bang_sua_loi: dict[int, int] | None = None
    ) -> int:
        """Chuan hoa chuoi nam GSO (VD: '2121' -> 2021, 'So bo 2025' -> 2025).

        Tham so:
            gia_tri: gia tri nam tho doc tu tep JSON hoac Excel GSO.
            bang_sua_loi: tu dien sua nam bi nhap sai (mac dinh {2121: 2021}).

        Tra ve:
            So nguyen nam hop le (4 chu so).

        Ngoai le:
            Khong co.
        """
        sua_loi = bang_sua_loi if bang_sua_loi is not None else {2121: 2021}
        khop = re.search(r"\d{4}", str(gia_tri))
        nam = int(khop.group(0)) if khop else 0
        return int(sua_loi.get(nam, nam))

    def lam_sach_va_gop_gso(
        self, df_nguon_thu: pd.DataFrame, df_nhom_thu_nhap: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa nam, lam phang va hop nhat 2 bang GSO theo Dia phuong va Nam.

        Tham so:
            df_nguon_thu: bang doc tu V14.28.json.
            df_nhom_thu_nhap: bang doc tu V14.30.xlsx.

        Tra ve:
            Bang tong hop thu nhap theo tung nam (2010-2025).

        Ngoai le:
            DuLieuRongError: khi mot trong hai bang GSO rong.
            ThieuCotError: khi thieu cot khoa bat buoc.
        """
        if df_nguon_thu.empty or df_nhom_thu_nhap.empty:
            raise DuLieuRongError("Bang du lieu GSO dau vao rong.")

        for cot in ("Địa phương", "Năm", "Nguồn thu", "gia_tri"):
            if cot not in df_nguon_thu.columns:
                raise ThieuCotError(f"Bang nguon thu GSO thieu cot '{cot}'.")
        for cot in ("Địa phương", "Năm", "Nhóm thu nhập", "gia_tri"):
            if cot not in df_nhom_thu_nhap.columns:
                raise ThieuCotError(f"Bang nhom thu nhap GSO thieu cot '{cot}'.")

        sua_loi_cfg = {
            int(k): int(v)
            for k, v in self._cau_hinh["lam_sach"].get("sua_loi_nam_gso", {}).items()
        }
        nguon = df_nguon_thu.copy()
        nhom = df_nhom_thu_nhap.copy()

        nguon["Địa phương"] = nguon["Địa phương"].astype(str).str.strip()
        nhom["Địa phương"] = nhom["Địa phương"].astype(str).str.strip()
        nguon["Năm"] = nguon["Năm"].apply(lambda x: self.chuan_hoa_nam(x, sua_loi_cfg))
        nhom["Năm"] = nhom["Năm"].apply(lambda x: self.chuan_hoa_nam(x, sua_loi_cfg))
        nguon["gia_tri"] = pd.to_numeric(nguon["gia_tri"], errors="coerce")
        nhom["gia_tri"] = pd.to_numeric(nhom["gia_tri"], errors="coerce")

        bang_nguon = nguon.pivot(
            index=["Địa phương", "Năm"], columns="Nguồn thu", values="gia_tri"
        ).reset_index()
        bang_nhom = nhom.pivot(
            index=["Địa phương", "Năm"], columns="Nhóm thu nhập", values="gia_tri"
        ).reset_index()

        bang_gop = pd.merge(
            bang_nguon,
            bang_nhom,
            on=["Địa phương", "Năm"],
            how="outer",
            indicator=True,
        )
        khong_khop_gso = int((bang_gop["_merge"] != "both").sum())
        if khong_khop_gso > 0:
            logger.warning(
                "Hop nhat GSO phat hien %d dong khong khop khoa Nam giua JSON va Excel.",
                khong_khop_gso,
            )
        bang_gop = bang_gop[bang_gop["_merge"] == "both"].drop(columns=["_merge"])
        return bang_gop.sort_values("Năm").reset_index(drop=True)

    def hop_nhat_tat_ca(
        self,
        df_bds_sach: pd.DataFrame,
        df_nguon_thu: pd.DataFrame,
        df_nhom_thu_nhap: pd.DataFrame,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Hop nhat bang bat dong san sach voi thu nhap GSO nam moi nhat va tinh PIR.

        Tham so:
            df_bds_sach: bang bat dong san da lam sach.
            df_nguon_thu: bang thu nhap theo nguon thu (V14.28.json).
            df_nhom_thu_nhap: bang thu nhap theo 5 nhom (V14.30.xlsx).

        Tra ve:
            Bo hai DataFrame: (bang_bds_hop_nhat, bang_thu_nhap_theo_nam).

        Ngoai le:
            DuLieuRongError: khi bang dau vao rong hoac khong con dong nao sau hop nhat.
        """
        if df_bds_sach.empty:
            raise DuLieuRongError("Bang bat dong san sach rong, khong the hop nhat.")

        bang_gso = self.lam_sach_va_gop_gso(df_nguon_thu, df_nhom_thu_nhap)
        nam_moi_nhat = int(bang_gso["Năm"].max())
        gso_hien_hanh = bang_gso[bang_gso["Năm"] == nam_moi_nhat].copy()

        bang_gop = pd.merge(
            df_bds_sach,
            gso_hien_hanh,
            left_on="Province",
            right_on="Địa phương",
            how="left",
            indicator=True,
        )
        khong_khop = int((bang_gop["_merge"] != "both").sum())
        self._so_dong_khong_khop = khong_khop
        if khong_khop > 0:
            logger.warning(
                "Hop nhat BDS-GSO loai bo %d dong khong khop khoa tinh/thanh.",
                khong_khop,
            )
        bang_gop = (
            bang_gop[bang_gop["_merge"] == "both"]
            .drop(columns=["_merge", "Địa phương"])
            .rename(columns={"Năm": "Nam_Thu_Nhap"})
            .reset_index(drop=True)
        )
        if bang_gop.empty:
            raise DuLieuRongError("Khong co dong nao khop khoa tinh/thanh giua BDS va GSO.")

        pt_cfg = self._cau_hinh["phan_tich"]
        cot_bq = pt_cfg["cot_thu_nhap_binh_quan"]
        so_thang = float(pt_cfg["so_thang_mot_nam"])
        he_so = float(pt_cfg["he_so_quy_doi_trieu"])
        dt_chuan = float(pt_cfg.get("dien_tich_chuan_m2", 60.0))

        thu_nhap_thang_trieu = bang_gop[cot_bq].to_numpy(dtype=float) / he_so
        thu_nhap_nam = thu_nhap_thang_trieu * so_thang
        don_gia_mang = bang_gop["Don_Gia_Trieu_M2"].to_numpy(dtype=float)

        bang_gop["Thu_Nhap_Thang_Trieu"] = np.round(thu_nhap_thang_trieu, 4)
        bang_gop["Thu_Nhap_Nam_Trieu"] = np.round(thu_nhap_nam, 2)
        bang_gop["Thang_Thu_Nhap_1M2"] = np.round(
            np.divide(don_gia_mang, thu_nhap_thang_trieu), 2
        )
        bang_gop["So_Nam_Dien_Tich_Chuan"] = np.round(
            np.divide(don_gia_mang * dt_chuan, thu_nhap_nam), 2
        )
        bang_gop["So_Nam_Thu_Nhap"] = np.round(
            np.divide(bang_gop["Price"].to_numpy(dtype=float), thu_nhap_nam),
            2,
        )
        logger.info(
            "Hop nhat BDS-GSO (nam %d): so_dong=%d, khong_khop=%d",
            nam_moi_nhat,
            len(bang_gop),
            khong_khop,
        )
        return bang_gop, bang_gso


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Ham cong khai lam sach bang du lieu bat dong san.

    Tham so:
        df: bang du lieu tho can lam sach (khong bi sua truc tiep).

    Tra ve:
        Bang du lieu moi da duoc lam sach.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
        DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
    """
    bo_lam_sach = BoLamSachBatDongSan()
    return bo_lam_sach.xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tinh thong ke 4 loai khuyet tat da xu ly giua bang truoc va sau lam sach.

    Tham so:
        truoc: bang du lieu tho truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom dung 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai,
        danh_muc_chuan_hoa.

    Ngoai le:
        ThieuCotError: khi bang truoc thieu cot bat buoc.
        DuLieuRongError: khi bang truoc rong hoac cot cot loi toan gia tri thieu.
    """
    _ = sau
    bo_lam_sach = BoLamSachBatDongSan()
    bo_lam_sach.xu_ly(truoc)
    return bo_lam_sach.thong_ke
