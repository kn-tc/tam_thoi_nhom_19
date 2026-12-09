"""Cac lop va ham lam sach du lieu tin dang, phan loai dia ban va hop nhat thu nhap GSO."""

import logging
import re
import unicodedata

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    DuLieuRongError,
    GiaTriKhongHopLeError,
    LoiDuLieuError,
    LoiHopNhatError,
    ThieuCotError,
)

logger = logging.getLogger(__name__)

MAU_DON_VI_HANH_CHINH = re.compile(r"^(quận|huyện|thành phố|thị xã|tp\.?)\s", re.IGNORECASE)
MAU_PHUONG_XA = re.compile(r"^(phường|xã|thị trấn|đặc khu)\s", re.IGNORECASE)


class BoAnhXaDiaBan:
    """Lop phan loai chuoi dia chi ve dia ban lich su TP.HCM truoc sap nhap 07/2025."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao bang tra cuu quan/huyen cu va don vi cap xa moi tu cau hinh.

        Tham so:
            cau_hinh: doi tuong CauHinh co muc pham_vi_dia_ly.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu muc pham_vi_dia_ly.
        """
        pv = cau_hinh["pham_vi_dia_ly"]
        self._ten_tinh_cu: str = pv["ten_tinh_cu"]
        self._ten_tinh_moi: str = pv["ten_tinh_moi"]
        self._nhan: dict[str, str] = dict(pv["nhan_pham_vi"])

        self._quan_cu: dict[str, tuple[str, str]] = {}
        for quan in pv["quan_noi_thanh"]:
            self._quan_cu[self.chuan_hoa_chuoi(quan).lower()] = (quan, pv["khu_vuc_noi_thanh"])
        for huyen in pv["huyen_ngoai_thanh"]:
            self._quan_cu[self.chuan_hoa_chuoi(huyen).lower()] = (
                huyen,
                pv["khu_vuc_ngoai_thanh"],
            )
        for bi_danh, quan in pv.get("bi_danh_quan_huyen", {}).items():
            self._quan_cu[self.chuan_hoa_chuoi(bi_danh).lower()] = self._quan_cu[
                self.chuan_hoa_chuoi(quan).lower()
            ]

        trong_pham_vi = self._nhan["trong_pham_vi"]
        self._don_vi_moi: dict[str, tuple[str, str, str]] = {}
        for quan, cac_don_vi in pv["don_vi_moi_tphcm_cu"].items():
            _, khu_vuc = self._quan_cu[self.chuan_hoa_chuoi(quan).lower()]
            for don_vi in cac_don_vi:
                self._don_vi_moi[self.chuan_hoa_chuoi(don_vi).lower()] = (
                    trong_pham_vi,
                    quan,
                    khu_vuc,
                )
        for khoa_ds, khoa_nhan in (
            ("don_vi_moi_binh_duong_cu", "binh_duong_cu"),
            ("don_vi_moi_ba_ria_vung_tau_cu", "ba_ria_vung_tau_cu"),
        ):
            for don_vi in pv[khoa_ds]:
                self._don_vi_moi[self.chuan_hoa_chuoi(don_vi).lower()] = (
                    self._nhan[khoa_nhan],
                    "",
                    "",
                )

    @property
    def nhan_pham_vi(self) -> dict[str, str]:
        """Tra ve ban sao bang nhan pham vi (trong pham vi, hai tinh cu, khong xac dinh...).

        Tham so:
            Khong co.

        Tra ve:
            Tu dien ma nhan -> nhan hien thi.

        Ngoai le:
            Khong co.
        """
        return dict(self._nhan)

    def __len__(self) -> int:
        """Tra ve so don vi cap xa moi co trong bang tra cuu.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen so don vi cap xa moi.

        Ngoai le:
            Khong co.
        """
        return len(self._don_vi_moi)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bang tra cuu.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi gom so bien the quan/huyen cu va so don vi cap xa moi.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoAnhXaDiaBan(so_bien_the_quan_huyen={len(self._quan_cu)}, "
            f"so_don_vi_moi={len(self._don_vi_moi)})"
        )

    @staticmethod
    def chuan_hoa_chuoi(gia_tri: object) -> str:
        """Chuan hoa Unicode NFC, dau thanh kieu moi va khoang trang cho chuoi dia chi.

        Tham so:
            gia_tri: gia tri o dia chi tho.

        Tra ve:
            Chuoi da chuan hoa; chuoi rong neu gia tri khong phai chuoi.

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

    def _tach_thanh_phan(self, dia_chi: object) -> list[str]:
        """Tach chuoi dia chi theo dau phay thanh danh sach thanh phan da chuan hoa."""
        chuoi = self.chuan_hoa_chuoi(dia_chi)
        return [phan.strip() for phan in chuoi.split(",") if phan.strip()]

    def _tim_quan_cu(self, cac_phan: list[str]) -> tuple[int, tuple[str, str] | None]:
        """Tim quan/huyen ghi tuong minh tu phai sang trai; tra ve (vi tri, ket qua)."""
        for vi_tri in range(len(cac_phan) - 2, -1, -1):
            khoa = cac_phan[vi_tri].lower()
            if khoa in self._quan_cu:
                return vi_tri, self._quan_cu[khoa]
            if MAU_DON_VI_HANH_CHINH.match(khoa):
                return vi_tri, None
        return -1, None

    def thu_thap_phuong_cu(self, cac_dia_chi: pd.Series) -> dict[str, set[str]]:
        """Thu thap ten phuong/xa cu kem quan/huyen tu cac dia chi ghi tuong minh quan/huyen.

        Tham so:
            cac_dia_chi: cot Location cua bang du lieu.

        Tra ve:
            Tu dien ten phuong/xa (chu thuong) -> tap quan/huyen lich su chua ten do.

        Ngoai le:
            Khong co.
        """
        ket_qua: dict[str, set[str]] = {}
        for dia_chi in cac_dia_chi:
            cac_phan = self._tach_thanh_phan(dia_chi)
            vi_tri, quan = self._tim_quan_cu(cac_phan)
            if quan is None or vi_tri < 1:
                continue
            ten_phuong = cac_phan[vi_tri - 1].lower()
            if MAU_PHUONG_XA.match(ten_phuong):
                ket_qua.setdefault(ten_phuong, set()).add(quan[0])
        return ket_qua

    def phan_loai(
        self,
        dia_chi: object,
        phuong_cu: dict[str, set[str]] | None = None,
    ) -> tuple[str, str, str]:
        """Phan loai mot dia chi thanh (Pham_Vi, Quan_Huyen, Khu_Vuc).

        Quy tac: (1) tinh/thanh o thanh phan cuoi; (2) quan/huyen ghi tuong minh duoc
        uu tien; (3) neu khong co, tra ten phuong/xa moi theo Nghi quyet 1685; dia chi ghi
        TP.HCM cu nhung chi co ten phuong ma ten do vua la phuong cu cua quan khac thi
        danh dau mau thuan.

        Tham so:
            dia_chi: chuoi dia chi trong cot Location.
            phuong_cu: tu dien ten phuong cu -> tap quan/huyen (tu thu_thap_phuong_cu).

        Tra ve:
            Bo ba chuoi; Quan_Huyen va Khu_Vuc rong neu ngoai pham vi hoac bi cach ly.

        Ngoai le:
            Khong co.
        """
        cac_phan = self._tach_thanh_phan(dia_chi)
        if len(cac_phan) < 2:
            return (self._nhan["khong_xac_dinh"], "", "")

        tinh = cac_phan[-1]
        if tinh not in (self._ten_tinh_cu, self._ten_tinh_moi):
            return (self._nhan["tinh_khac"], "", "")

        _, quan = self._tim_quan_cu(cac_phan)
        if quan is not None:
            return (self._nhan["trong_pham_vi"], quan[0], quan[1])

        ten_don_vi = cac_phan[-2].lower()
        if ten_don_vi not in self._don_vi_moi:
            return (self._nhan["khong_xac_dinh"], "", "")

        pham_vi, quan_moi, khu_vuc = self._don_vi_moi[ten_don_vi]
        if tinh == self._ten_tinh_cu and phuong_cu:
            quan_cu_trung_ten = phuong_cu.get(ten_don_vi, set())
            if quan_cu_trung_ten and quan_cu_trung_ten != {quan_moi}:
                return (self._nhan["mau_thuan"], "", "")
        return (pham_vi, quan_moi, khu_vuc)


class BoLamSachBatDongSan:
    """Lop lam sach bat bien bang tin dang bat dong san theo tham so cau hinh."""

    def __init__(
        self,
        cau_hinh: CauHinh | None = None,
        bo_anh_xa: BoAnhXaDiaBan | None = None,
    ) -> None:
        """Khoi tao bo lam sach voi doi tuong cau hinh va bo anh xa dia ban (quan he chua).

        Tham so:
            cau_hinh: doi tuong CauHinh; neu None se nap cau_hinh.yaml mac dinh.
            bo_anh_xa: doi tuong BoAnhXaDiaBan; neu None se tao tu cau_hinh.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh mac dinh khong hop le.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._bo_anh_xa = bo_anh_xa if bo_anh_xa is not None else BoAnhXaDiaBan(self._cau_hinh)
        self._thong_ke: dict[str, int] = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }
        self._luong_loc: list[dict[str, object]] = []
        self._bang_pham_vi: pd.DataFrame = pd.DataFrame()
        self._so_dong_sau: int = 0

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
        """Tra ve ban sao thong ke 4 loai khuyet tat cua lan xu ly gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            Khong co.
        """
        return self._thong_ke.copy()

    @property
    def luong_loc(self) -> list[dict[str, object]]:
        """Tra ve bang luong loc: moi buoc gom so dong vao, ra, bi loai va ly do.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach tu dien theo thu tu cac buoc; cac buoc khong chong lap.

        Ngoai le:
            Khong co.
        """
        return [dict(buoc) for buoc in self._luong_loc]

    @property
    def bang_pham_vi(self) -> pd.DataFrame:
        """Tra ve bang dem so tin theo pham vi dia ly va loai hinh (truoc khi loai).

        Tham so:
            Khong co.

        Tra ve:
            DataFrame gom Pham_Vi, Property Type, so_tin.

        Ngoai le:
            Khong co.
        """
        return self._bang_pham_vi.copy()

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
        return f"BoLamSachBatDongSan(so_dong_sach={self._so_dong_sau}, {self._bo_anh_xa!r})"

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
        cot_thieu = [cot for cot in lam_sach_cfg["cot_bat_buoc"] if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {cot_thieu}")
        if df.empty:
            raise DuLieuRongError("Bang du lieu dau vao rong (0 dong).")
        for cot in lam_sach_cfg["cot_khong_thieu"]:
            if df[cot].isna().all():
                raise DuLieuRongError(f"Cot bat buoc '{cot}' chua toan gia tri thieu (NaN).")

    def _ghi_buoc(self, ten_buoc: str, vao: int, ra: int, ly_do: str) -> None:
        """Ghi mot buoc vao luong loc va nhat ky."""
        self._luong_loc.append(
            {"buoc": ten_buoc, "so_dong_vao": vao, "so_dong_ra": ra,
             "so_dong_loai": vao - ra, "ly_do": ly_do}
        )
        logger.info(
            "Lam sach | buoc=%s | vao=%d | ra=%d | loai=%d | ly_do=%s",
            ten_buoc, vao, ra, vao - ra, ly_do,
        )

    def _chuan_hoa_danh_muc(self, sach: pd.DataFrame) -> int:
        """Chuan hoa Province, Property Type, Location tai cho; tra ve so o da thay doi."""
        cfg = self._cau_hinh["lam_sach"]
        so_o = 0
        for cot, anh_xa in (("Province", cfg["anh_xa_tinh"]),
                            ("Property Type", cfg["anh_xa_loai_hinh"])):
            goc = sach[cot].astype(str)
            moi = goc.str.strip().str.lower().map(anh_xa).fillna(goc.str.strip())
            so_o += int((goc != moi).sum())
            sach[cot] = moi
        goc_loc = sach["Location"].astype(str)
        moi_loc = goc_loc.map(self._bo_anh_xa.chuan_hoa_chuoi)
        so_o += int((goc_loc != moi_loc).sum())
        sach["Location"] = moi_loc
        return so_o

    def _mat_na_ngoai_nguong(self, df: pd.DataFrame) -> pd.Series:
        """Tra ve mat na cac dong nam ngoai khoang dong [min, max] cua loai hinh tuong ung."""
        hop_le = pd.Series(True, index=df.index)
        for loai_hinh, ts in self._cau_hinh["lam_sach"]["nguong_outlier"].items():
            cua_loai = df["Property Type"] == loai_hinh
            dieu_kien = (
                df["Price"].between(ts["gia_min"], ts["gia_max"])
                & df["Area"].between(ts["dien_tich_min"], ts["dien_tich_max"])
                & df["Don_Gia_Trieu_M2"].between(ts["don_gia_min"], ts["don_gia_max"])
            )
            hop_le &= ~cua_loai | dieu_kien
        return ~hop_le

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien quy trinh lam sach bat bien cho bang tin dang bat dong san.

        Cac buoc loai dong noi tiep nhau nen khong chong lap: thieu gia tri -> sai kieu/mien
        -> loai hinh ngoai pham vi -> ngoai dia gioi TP.HCM cu -> cach ly dia chi khong xac
        dinh/mau thuan -> trung lap -> ngoai nguong nghiep vu.

        Tham so:
            df: bang du lieu tho (khong bi thay doi sau khi goi ham).

        Tra ve:
            Bang moi da lam sach, them cot Pham_Vi, Quan_Huyen, Khu_Vuc, Don_Gia_Trieu_M2.

        Ngoai le:
            ThieuCotError: khi bang thieu cot bat buoc.
            DuLieuRongError: khi bang rong hoac cot cot loi toan NaN.
        """
        self.kiem_tra_dau_vao(df)
        cfg = self._cau_hinh["lam_sach"]
        nhan = self._bo_anh_xa.nhan_pham_vi
        self._luong_loc = []
        sach = df.copy(deep=True)
        sach = sach.drop(columns=[c for c in cfg.get("cot_loai_bo_dau_ra", []) if c in sach])
        so_dong_tho = len(sach)

        # 1. Gia tri thieu o cot cot loi: dem so o, loai dong.
        cot_khong_thieu = cfg["cot_khong_thieu"]
        so_o_thieu = int(sach[cot_khong_thieu].isna().sum().sum())
        vao = len(sach)
        sach = sach.dropna(subset=cot_khong_thieu)
        self._ghi_buoc("thieu_gia_tri", vao, len(sach), f"thieu o cot {cot_khong_thieu}")

        # 2. Chuan hoa danh muc (khong loai dong).
        so_o_chuan_hoa = self._chuan_hoa_danh_muc(sach)

        # 3. Sai kieu / sai mien: gia, dien tich khong phai so duong; ngay sai dinh dang.
        gia = pd.to_numeric(sach["Price"], errors="coerce")
        dien_tich = pd.to_numeric(sach["Area"], errors="coerce")
        ngay = pd.to_datetime(
            sach["Last Updated Date"], format=cfg["dinh_dang_ngay"], errors="coerce"
        )
        sai_kieu = (
            gia.isna() | dien_tich.isna() | ngay.isna()
            | ~np.isfinite(gia) | ~np.isfinite(dien_tich) | (gia <= 0) | (dien_tich <= 0)
        )
        sach["Price"], sach["Area"], sach["Last Updated Date"] = gia, dien_tich, ngay
        so_sai_kieu = int(sai_kieu.sum())
        vao = len(sach)
        sach = sach.loc[~sai_kieu]
        self._ghi_buoc("sai_kieu_hoac_mien", vao, len(sach), "gia/dien tich <= 0, ngay sai")

        # 4. Loai hinh ngoai pham vi nha o / dat o.
        vao = len(sach)
        sach = sach[sach["Property Type"].isin(cfg["loai_hinh_phan_tich"])]
        self._ghi_buoc("loai_hinh_ngoai_pham_vi", vao, len(sach), "kho, van phong, nha tro...")

        # 5. Pham vi dia ly: chi giu dia gioi TP.HCM truoc sap nhap.
        phuong_cu = self._bo_anh_xa.thu_thap_phuong_cu(sach["Location"])
        phan_loai = [self._bo_anh_xa.phan_loai(dc, phuong_cu) for dc in sach["Location"]]
        sach = sach.assign(
            Pham_Vi=[p[0] for p in phan_loai],
            Quan_Huyen=[p[1] for p in phan_loai],
            Khu_Vuc=[p[2] for p in phan_loai],
        )
        self._bang_pham_vi = (
            sach.groupby(["Pham_Vi", "Property Type"]).size().rename("so_tin").reset_index()
        )
        for khoa_nhan, ten_buoc in (
            ("binh_duong_cu", "ngoai_dia_gioi_binh_duong_cu"),
            ("ba_ria_vung_tau_cu", "ngoai_dia_gioi_ba_ria_vung_tau_cu"),
            ("tinh_khac", "ngoai_dia_gioi_tinh_khac"),
            ("khong_xac_dinh", "cach_ly_dia_chi_khong_xac_dinh"),
            ("mau_thuan", "cach_ly_dia_chi_mau_thuan"),
        ):
            vao = len(sach)
            sach = sach[sach["Pham_Vi"] != nhan[khoa_nhan]]
            self._ghi_buoc(ten_buoc, vao, len(sach), f"Pham_Vi = {nhan[khoa_nhan]}")

        # 6. Ban ghi trung: theo Listing ID, roi theo noi dung tin.
        id_so = pd.to_numeric(sach["Listing ID"], errors="coerce")
        sach["Listing ID"] = np.where(
            id_so.notna(),
            id_so.fillna(0).astype("int64").astype(str),
            sach["Listing ID"].astype(str).str.strip(),
        )
        vao = len(sach)
        sach = sach.drop_duplicates(subset=["Listing ID"], keep="first")
        sach = sach.drop_duplicates(subset=cfg["cot_khoa_trung_noi_dung"], keep="first")
        so_trung = vao - len(sach)
        self._ghi_buoc("ban_ghi_trung", vao, len(sach), "trung Listing ID hoac noi dung")

        # 7. Nguong nghiep vu theo loai hinh (khoang dong).
        sach["Don_Gia_Trieu_M2"] = sach["Price"] / sach["Area"]
        vao = len(sach)
        sach = sach.loc[~self._mat_na_ngoai_nguong(sach)]
        self._ghi_buoc("ngoai_nguong_nghiep_vu", vao, len(sach), "nguong_outlier theo loai hinh")

        tong_loai = sum(int(b["so_dong_loai"]) for b in self._luong_loc)
        if so_dong_tho - tong_loai != len(sach):
            raise LoiDuLieuError("Luong loc khong khop: tong so dong bi loai sai.")

        self._thong_ke = {
            "gia_tri_thieu": so_o_thieu,
            "ban_ghi_trung": so_trung,
            "kieu_sai": so_sai_kieu,
            "danh_muc_chuan_hoa": so_o_chuan_hoa,
        }
        self._so_dong_sau = len(sach)
        logger.info("Lam sach BDS: vao=%d, ra=%d, thong_ke=%s",
                    so_dong_tho, self._so_dong_sau, self._thong_ke)
        return sach.reset_index(drop=True)


class BoHopNhatDuLieu:
    """Lop chuan hoa hai bang thu nhap GSO va ghep thu nhap nam tham chieu vao tin dang."""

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
        """Tra ve so dong tin dang khong khop khoa tinh/thanh trong lan hop nhat gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen so dong khong khop.

        Ngoai le:
            Khong co.
        """
        return self._so_dong_khong_khop

    @staticmethod
    def chuan_hoa_nam(gia_tri: object, bang_sua_loi: dict[int, int] | None = None) -> int:
        """Chuan hoa nhan nam GSO (VD: '2121' -> 2021, 'So bo 2025' -> 2025).

        Tham so:
            gia_tri: nhan nam tho doc tu tep JSON hoac Excel GSO.
            bang_sua_loi: tu dien sua nam nhap sai; mac dinh rong (khong sua).

        Tra ve:
            So nguyen nam; 0 neu khong tim thay 4 chu so.

        Ngoai le:
            Khong co.
        """
        sua_loi = bang_sua_loi if bang_sua_loi is not None else {}
        khop = re.search(r"\d{4}", str(gia_tri))
        nam = int(khop.group(0)) if khop else 0
        return int(sua_loi.get(nam, nam))

    def _chuan_hoa_bang_gso(self, df: pd.DataFrame, cot_chieu: str) -> pd.DataFrame:
        """Kiem tra cot, chuan hoa nam/so lieu va pivot bang GSO ve grain (dia phuong, nam)."""
        if df.empty:
            raise DuLieuRongError("Bang du lieu GSO dau vao rong.")
        cot_thieu = [c for c in ("Địa phương", "Năm", cot_chieu, "gia_tri") if c not in df]
        if cot_thieu:
            raise ThieuCotError(f"Bang GSO thieu cot {cot_thieu}.")
        sua_loi = {
            int(k): int(v)
            for k, v in self._cau_hinh["lam_sach"].get("sua_loi_nam_gso", {}).items()
        }
        bang = df.copy()
        bang["Địa phương"] = bang["Địa phương"].astype(str).str.strip()
        bang["So_Bo"] = bang["Năm"].astype(str).str.contains("sơ bộ", case=False)
        bang["Năm"] = bang["Năm"].map(lambda x: self.chuan_hoa_nam(x, sua_loi))
        bang["gia_tri"] = pd.to_numeric(bang["gia_tri"], errors="coerce")
        if bang.duplicated(["Địa phương", "Năm", cot_chieu]).any():
            raise LoiHopNhatError(f"Bang GSO co khoa trung (Địa phương, Năm, {cot_chieu}).")
        rong = bang.pivot(index=["Địa phương", "Năm"], columns=cot_chieu, values="gia_tri")
        rong["So_Bo"] = bang.groupby(["Địa phương", "Năm"])["So_Bo"].any()
        return rong.reset_index()

    def lam_sach_va_gop_gso(
        self, df_nguon_thu: pd.DataFrame, df_nhom_thu_nhap: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa nam, pivot va ghep 2 bang GSO theo khoa (Dia phuong, Nam).

        Tham so:
            df_nguon_thu: bang doc tu V14.28.json (grain: dia phuong-nam-nguon thu).
            df_nhom_thu_nhap: bang doc tu V14.30.xlsx (grain: dia phuong-nam-nhom).

        Tra ve:
            Bang mot dong cho moi (Dia phuong, Nam), co cot Trang_Thai va Khop_Nguon.

        Ngoai le:
            DuLieuRongError: khi mot trong hai bang GSO rong.
            ThieuCotError: khi thieu cot khoa bat buoc.
            LoiHopNhatError: khi bang GSO co khoa trung.
        """
        bang_nguon = self._chuan_hoa_bang_gso(df_nguon_thu, "Nguồn thu")
        bang_nhom = self._chuan_hoa_bang_gso(df_nhom_thu_nhap, "Nhóm thu nhập")
        bang_gop = pd.merge(
            bang_nguon, bang_nhom, on=["Địa phương", "Năm"], how="outer",
            validate="one_to_one", indicator="Khop_Nguon", suffixes=("_json", "_excel"),
        )
        bang_gop["Trang_Thai"] = np.where(
            bang_gop["So_Bo_json"].fillna(False) | bang_gop["So_Bo_excel"].fillna(False),
            "Sơ bộ", "Chính thức",
        )
        bang_gop = bang_gop.drop(columns=["So_Bo_json", "So_Bo_excel"])
        bang_gop["Khop_Nguon"] = bang_gop["Khop_Nguon"].astype(str)
        khong_khop = bang_gop[bang_gop["Khop_Nguon"] != "both"]
        if not khong_khop.empty:
            logger.warning("GSO: %d (dia phuong, nam) chi co o mot nguon: %s",
                           len(khong_khop), khong_khop["Năm"].tolist())

        cot_bq = self._cau_hinh["phan_tich"]["cot_thu_nhap_binh_quan"]
        if "Tổng số" in bang_gop and cot_bq in bang_gop:
            lech = (bang_gop["Tổng số"] - bang_gop[cot_bq]).abs()
            nam_lech = bang_gop.loc[lech > 1.0, "Năm"].tolist()
            logger.info("GSO: doi chieu 'Tổng số' (JSON) voi '%s' (Excel): nam lech > 1 = %s",
                        cot_bq, nam_lech)
        return bang_gop.sort_values(["Địa phương", "Năm"]).reset_index(drop=True)

    def hop_nhat_tat_ca(
        self,
        df_bds_sach: pd.DataFrame,
        df_nguon_thu: pd.DataFrame,
        df_nhom_thu_nhap: pd.DataFrame,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Ghep thu nhap GSO cua nam tham chieu (mot dong/tinh) vao tung tin dang.

        Tham so:
            df_bds_sach: bang tin dang da lam sach.
            df_nguon_thu: bang thu nhap theo nguon thu (V14.28.json).
            df_nhom_thu_nhap: bang thu nhap theo 5 nhom (V14.30.xlsx).

        Tra ve:
            Bo hai DataFrame: (bang_tin_dang_hop_nhat, bang_thu_nhap_theo_nam).

        Ngoai le:
            DuLieuRongError: khi bang tin dang rong hoac khong dong nao khop khoa.
            LoiHopNhatError: khi khong co thu nhap nam tham chieu hoac phep ghep nhan dong.
            GiaTriKhongHopLeError: khi thu nhap tham chieu khong duong hoac khong huu han.
        """
        if df_bds_sach.empty:
            raise DuLieuRongError("Bang bat dong san sach rong, khong the hop nhat.")
        pt_cfg = self._cau_hinh["phan_tich"]
        nam = int(pt_cfg["nam_thu_nhap_tham_chieu"])
        cot_thu_nhap = [pt_cfg["cot_thu_nhap_binh_quan"], *pt_cfg["cac_nhom_thu_nhap"]]

        bang_gso = self.lam_sach_va_gop_gso(df_nguon_thu, df_nhom_thu_nhap)
        tham_chieu = bang_gso[(bang_gso["Năm"] == nam) & (bang_gso["Khop_Nguon"] == "both")]
        if tham_chieu.empty:
            raise LoiHopNhatError(f"BLOCKED: khong co thu nhap GSO nam {nam} o ca hai nguon.")
        cot_thieu = [c for c in cot_thu_nhap if c not in tham_chieu]
        if cot_thieu:
            raise ThieuCotError(f"Bang thu nhap GSO thieu cot {cot_thieu}.")
        gia_tri = tham_chieu[cot_thu_nhap].to_numpy(dtype=float)
        if not np.all(np.isfinite(gia_tri)) or np.any(gia_tri <= 0):
            raise GiaTriKhongHopLeError(f"Thu nhap GSO nam {nam} co gia tri <= 0 hoac thieu.")

        ben_phai = tham_chieu[["Địa phương", "Năm", "Trang_Thai", *cot_thu_nhap]].rename(
            columns={"Năm": "Nam_Thu_Nhap", "Trang_Thai": "Trang_Thai_Thu_Nhap"}
        )
        try:
            bang_gop = pd.merge(
                df_bds_sach, ben_phai, left_on="Province", right_on="Địa phương",
                how="left", validate="many_to_one", indicator=True,
            )
        except pd.errors.MergeError as err:
            raise LoiHopNhatError(f"Khoa ghep thu nhap GSO khong duy nhat: {err}") from err
        if len(bang_gop) != len(df_bds_sach):
            raise LoiHopNhatError("Phep ghep BDS-GSO lam thay doi so dong.")

        khop = bang_gop["_merge"] == "both"
        self._so_dong_khong_khop = int((~khop).sum())
        logger.info(
            "Hop nhat BDS-GSO nam %d: vao=%d, khop=%d, khong_khop=%d (gia tri Province: %s)",
            nam, len(bang_gop), int(khop.sum()), self._so_dong_khong_khop,
            sorted(bang_gop.loc[~khop, "Province"].astype(str).unique().tolist()),
        )
        bang_gop = bang_gop[khop].drop(columns=["_merge", "Địa phương"]).reset_index(drop=True)
        if bang_gop.empty:
            raise DuLieuRongError("Khong co dong nao khop khoa tinh/thanh giua BDS va GSO.")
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
    return BoLamSachBatDongSan().xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tinh thong ke 4 loai khuyet tat da xu ly giua bang truoc va sau lam sach.

    Tham so:
        truoc: bang du lieu tho truoc khi lam sach.
        sau: bang du lieu tra ve tu lam_sach(truoc).

    Tra ve:
        Tu dien gom dung 4 khoa: gia_tri_thieu (so o), ban_ghi_trung (so dong),
        kieu_sai (so dong), danh_muc_chuan_hoa (so o).

    Ngoai le:
        ThieuCotError: khi bang truoc thieu cot bat buoc.
        DuLieuRongError: khi bang truoc rong hoac cot cot loi toan gia tri thieu.
        LoiDuLieuError: khi `sau` khong phai ket qua lam sach cua `truoc`.
    """
    bo_lam_sach = BoLamSachBatDongSan()
    bo_lam_sach.xu_ly(truoc)
    if len(bo_lam_sach) != len(sau):
        raise LoiDuLieuError(
            f"Bang `sau` co {len(sau)} dong, khac {len(bo_lam_sach)} dong khi lam sach `truoc`."
        )
    return bo_lam_sach.thong_ke
