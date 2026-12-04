import re
import pandas as pd

from .lop_co_so import ThieuCotError


class BoLamSachBatDongSan:
    """Lop chiu trach nhiem lam sach va chuan hoa bang du lieu bat dong san."""

    COT_BAT_BUOC = [
        "Title",
        "Price",
        "Area",
        "Location",
        "Listing ID",
        "Property Type",
        "Province",
        "Last Updated Date",
    ]

    def __init__(self, bang_anh_xa_tinh: dict[str, str] | None = None) -> None:
        """Khoi tao bo lam sach voi bang anh xa chuan hoa ten tinh/thanh.

        Tham so:
            bang_anh_xa_tinh: tu dien anh xa ma tinh sang ten chuan (VD: tp-ho-chi-minh).
        """
        self.bang_anh_xa_tinh = bang_anh_xa_tinh or {
            "tp-ho-chi-minh": "TP. Hồ Chí Minh",
            "ho chi minh": "TP. Hồ Chí Minh",
        }
        self._thong_ke: dict[str, int] = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }

    @property
    def thong_ke(self) -> dict[str, int]:
        """Tra ve ban sao thong ke so luong khuyet tat da xu ly."""
        return self._thong_ke.copy()

    @staticmethod
    def trich_xuat_quan_huyen(dia_chi: object) -> str:
        """Trich xuat ten Quan/Huyen/TP Thu Duc tu chuoi dia chi tu do.

        Tham so:
            dia_chi: chuoi dia chi trong cot Location.

        Tra ve:
            Ten Quan/Huyen da chuan hoa hoac 'Khong ro'.
        """
        if not isinstance(dia_chi, str) or not dia_chi.strip():
            return "Khong ro"

        mau = re.search(
            r"(Quận\s*\d+|Quận\s+[^,]+|Huyện\s+[^,]+|TP\.?\s*Thủ Đức|Thành phố\s*Thủ Đức)",
            dia_chi,
            flags=re.IGNORECASE,
        )
        if not mau:
            return "Khong ro"

        ket_qua = mau.group(1).strip()
        # Gop Quan 2, Quan 9, Quan Thu Duc thanh TP. Thu Duc cho nhat quan
        if re.search(r"(Quận\s*2|Quận\s*9|Thủ Đức)", ket_qua, flags=re.IGNORECASE):
            return "TP. Thủ Đức"
        return re.sub(r"\s+", " ", ket_qua).title()

    def kiem_tra_cot(self, df: pd.DataFrame) -> None:
        """Kiem tra bang du lieu co du cac cot bat buoc hay khong.

        Tham so:
            df: bang du lieu dau vao.

        Ngoai le:
            ThieuCotError: khi bang thieu it nhat mot cot bat buoc.
        """
        cot_thieu = [cot for cot in self.COT_BAT_BUOC if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {cot_thieu}")

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien quy trinh lam sach du lieu bat dong san.

        Tham so:
            df: bang du lieu tho ban dau.

        Tra ve:
            Bang du lieu moi da duoc lam sach, khong lam thay doi df goc.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
        """
        self.kiem_tra_cot(df)
        sach = df.copy()

        # 1. Xu ly gia tri thieu o cac cot cot loi (Price, Area, Location)
        so_thieu_truoc = int(sach[["Price", "Area", "Location"]].isna().sum().sum())
        sach = sach.dropna(subset=["Price", "Area", "Location"])
        self._thong_ke["gia_tri_thieu"] = so_thieu_truoc

        # 2. Xu ly kieu du lieu sai & gia tri bat hop ly (Price <= 0, Area <= 0, ngay gio)
        loi_gia_dien_tich = int(((sach["Price"] <= 0) | (sach["Area"] <= 0)).sum())
        sach = sach[(sach["Price"] > 0) & (sach["Area"] > 0)].copy()

        sach["Listing ID"] = sach["Listing ID"].astype("Int64").astype(str)
        ngay_chuyen = pd.to_datetime(
            sach["Last Updated Date"], format="%d/%m/%Y %H:%M", errors="coerce"
        )
        loi_ngay = int(ngay_chuyen.isna().sum())
        sach["Last Updated Date"] = ngay_chuyen
        sach = sach.dropna(subset=["Last Updated Date"])
        self._thong_ke["kieu_sai"] = loi_gia_dien_tich + loi_ngay

        # 3. Xu ly ban ghi trung (trung Listing ID hoac trung noi dung tin dang)
        truoc_trung = len(sach)
        sach = sach.drop_duplicates(subset=["Listing ID"], keep="first")
        sach = sach.drop_duplicates(
            subset=["Title", "Price", "Area", "Location"], keep="first"
        )
        self._thong_ke["ban_ghi_trung"] = truoc_trung - len(sach)

        # 4. Chuan hoa danh muc (Province de merge voi JSON, trich xuat Quan_Huyen)
        tinh_goc = sach["Province"].astype(str).str.strip().str.lower()
        tinh_moi = tinh_goc.map(self.bang_anh_xa_tinh).fillna(sach["Province"])
        so_doi_tinh = int((sach["Province"] != tinh_moi).sum())
        sach["Province"] = tinh_moi

        loai_goc = sach["Property Type"].astype(str)
        loai_moi = loai_goc.str.strip()
        so_doi_loai = int((loai_goc != loai_moi).sum())
        sach["Property Type"] = loai_moi

        sach["Quan_Huyen"] = sach["Location"].apply(self.trich_xuat_quan_huyen)
        sach["Don_Gia_Trieu_M2"] = (sach["Price"] / sach["Area"]).round(2)

        self._thong_ke["danh_muc_chuan_hoa"] = so_doi_tinh + so_doi_loai

        return sach.reset_index(drop=True)


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Ham cong khai lam sach bang du lieu bat dong san.

    Tham so:
        df: bang du lieu tho can lam sach.

    Tra ve:
        Bang du lieu moi da lam sach.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
    """
    bo_lam_sach = BoLamSachBatDongSan()
    return bo_lam_sach.xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tinh thong ke so luong khuyet tat da xu ly giua bang truoc va sau lam sach.

    Tham so:
        truoc: bang du lieu tho truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        ThieuCotError: khi bang truoc thieu cot bat buoc.
    """
    bo_lam_sach = BoLamSachBatDongSan()
    bo_lam_sach.xu_ly(truoc)
    return bo_lam_sach.thong_ke
class BoHopNhatDuLieu:
    """Lop lam sach du lieu GSO (JSON, Excel) va hop nhat voi bang bat dong san."""

    @staticmethod
    def chuan_hoa_nam(gia_tri: object) -> int:
        """Chuan hoa chuoi nam (VD: '2121' -> 2021, 'So bo 2025' -> 2025).

        Tham so:
            gia_tri: gia tri nam tho tu tep GSO.

        Tra ve:
            So nguyen nam hop le.
        """
        khop = re.search(r"\d{4}", str(gia_tri))
        nam = int(khop.group(0)) if khop else 0
        return 2021 if nam == 2121 else nam

    def lam_sach_va_gop_gso(
        self, df_nguon_thu: pd.DataFrame, df_nhom_thu_nhap: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa va hop nhat hai bang thu nhap GSO theo Dia phuong va Nam.

        Tham so:
            df_nguon_thu: bang doc tu V14.28.json.
            df_nhom_thu_nhap: bang doc tu V14.30.xlsx.

        Tra ve:
            Bang tong hop thu nhap theo tung nam (2010-2025).
        """
        nguon = df_nguon_thu.copy()
        nhom = df_nhom_thu_nhap.copy()

        nguon["Năm"] = nguon["Năm"].apply(self.chuan_hoa_nam)
        nhom["Năm"] = nhom["Năm"].apply(self.chuan_hoa_nam)

        bang_nguon = nguon.pivot(
            index=["Địa phương", "Năm"], columns="Nguồn thu", values="gia_tri"
        ).reset_index()

        bang_nhom = nhom.pivot(
            index=["Địa phương", "Năm"], columns="Nhóm thu nhập", values="gia_tri"
        ).reset_index()

        return pd.merge(
            bang_nguon,
            bang_nhom,
            on=["Địa phương", "Năm"],
            how="inner",
            suffixes=("_nguon", "_nhom"),
        )

    def hop_nhat_tat_ca(
        self,
        df_bds_sach: pd.DataFrame,
        df_nguon_thu: pd.DataFrame,
        df_nhom_thu_nhap: pd.DataFrame,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Hop nhat bang bat dong san da lam sach voi du lieu thu nhap GSO nam moi nhat.

        Tham so:
            df_bds_sach: bang bat dong san da qua ham lam_sach.
            df_nguon_thu: bang thu nhap theo nguon thu (V14.28.json).
            df_nhom_thu_nhap: bang thu nhap theo 5 nhom (V14.30.xlsx).

        Tra ve:
            Bo hai bang: (bang_bds_hop_nhat, bang_thu_nhap_theo_nam).
        """
        bang_gso = self.lam_sach_va_gop_gso(df_nguon_thu, df_nhom_thu_nhap)
        nam_moi_nhat = int(bang_gso["Năm"].max())
        gso_hien_hanh = bang_gso[bang_gso["Năm"] == nam_moi_nhat].copy()

        bang_bds_gop = pd.merge(
            df_bds_sach,
            gso_hien_hanh,
            left_on="Province",
            right_on="Địa phương",
            how="left",
        ).drop(columns=["Địa phương"])

        return bang_bds_gop, bang_gso