from pathlib import Path
from typing import Any
import yaml

from .lop_co_so import LoiCauHinhError


class CauHinh:
    """Lop doc, kiem tra va cung cap tham so cau hinh tu tep YAML."""

    KHOA_BAT_BUOC = (
        "du_an",
        "nguon_du_lieu",
        "duong_dan",
        "lam_sach",
        "pham_vi_dia_ly",
        "phan_tich",
        "bieu_do",
    )

    def __init__(
        self,
        du_lieu: dict[str, Any],
        duong_dan_tep: Path | None = None,
    ) -> None:
        """Khoi tao doi tuong cau hinh va kiem tra tinh day du cac muc bat buoc.

        Tham so:
            du_lieu: tu dien cau hinh da doc tu YAML.
            duong_dan_tep: duong dan toi tep cau hinh (tuy chon).

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh khong phai tu dien hoac thieu khoa bat buoc.
        """
        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Noi dung cau hinh phai la mot tu dien (mapping).")
        khoa_thieu = [k for k in self.KHOA_BAT_BUOC if k not in du_lieu]
        if khoa_thieu:
            raise LoiCauHinhError(
                f"Tep cau hinh thieu cac muc bat buoc: {khoa_thieu}"
            )
        self._du_lieu = du_lieu
        self._duong_dan_tep = duong_dan_tep
        self._kiem_tra_gia_tri()

    def _kiem_tra_gia_tri(self) -> None:
        """Kiem tra hop le cua seed, nguong outlier va tham so bieu do."""
        seed = self._du_lieu["du_an"].get("seed")
        if not isinstance(seed, int) or seed < 0:
            raise LoiCauHinhError(f"Gia tri seed khong hop le: {seed}")

        dpi = self._du_lieu["bieu_do"].get("dpi", 150)
        if not isinstance(dpi, int) or dpi < 150:
            raise LoiCauHinhError(f"Do phan giai dpi bieu do phai >= 150, nhan: {dpi}")

        nguong = self._du_lieu["lam_sach"].get("nguong_outlier", {})
        if not isinstance(nguong, dict) or not nguong:
            raise LoiCauHinhError("Thieu bang nguong_outlier trong muc lam_sach.")

        pt_cfg = self._du_lieu["phan_tich"]
        nam_tc = pt_cfg.get("nam_thu_nhap_tham_chieu")
        if not isinstance(nam_tc, int) or not 1990 <= nam_tc <= 2100:
            raise LoiCauHinhError(f"nam_thu_nhap_tham_chieu khong hop le: {nam_tc}")
        for khoa_so in ("so_thang_mot_nam", "he_so_quy_doi_trieu", "dien_tich_chuan_m2"):
            gia_tri = pt_cfg.get(khoa_so)
            if not isinstance(gia_tri, (int, float)) or gia_tri <= 0:
                raise LoiCauHinhError(f"Tham so phan_tich.{khoa_so} phai duong, nhan: {gia_tri}")

        pham_vi = self._du_lieu["pham_vi_dia_ly"]
        dia_ban_hop_le = set(pham_vi["quan_noi_thanh"]) | set(pham_vi["huyen_ngoai_thanh"])
        dia_ban_khai_bao = set(pham_vi["don_vi_moi_tphcm_cu"])
        if not dia_ban_khai_bao <= dia_ban_hop_le:
            raise LoiCauHinhError(
                "don_vi_moi_tphcm_cu chua dia ban ngoai danh sach noi/ngoai thanh: "
                f"{sorted(dia_ban_khai_bao - dia_ban_hop_le)}"
            )

        for loai, thong_so in nguong.items():
            if thong_so["gia_min"] >= thong_so["gia_max"]:
                raise LoiCauHinhError(f"Nguong gia khong hop le cho loai '{loai}'.")
            if thong_so["dien_tich_min"] >= thong_so["dien_tich_max"]:
                raise LoiCauHinhError(
                    f"Nguong dien tich khong hop le cho loai '{loai}'."
                )
            if thong_so["don_gia_min"] >= thong_so["don_gia_max"]:
                raise LoiCauHinhError(
                    f"Nguong don gia khong hop le cho loai '{loai}'."
                )

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Nap doi tuong CauHinh tu tep YAML.

        Tham so:
            duong_dan: duong dan toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinh da kiem tra hop le.

        Ngoai le:
            LoiCauHinhError: khi tep khong ton tai hoac cu phap YAML loi.
        """
        path = Path(duong_dan)
        if not path.exists():
            raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {path}")
        try:
            with path.open("r", encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except yaml.YAMLError as err:
            raise LoiCauHinhError(f"Loi cu phap YAML tai {path}: {err}") from err
        return cls(du_lieu=du_lieu, duong_dan_tep=path)

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Nap tep cau_hinh.yaml mac dinh o thu muc goc kho ma.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh doc tu cau_hinh.yaml goc.

        Ngoai le:
            LoiCauHinhError: khi khong tim thay tep cau_hinh.yaml mac dinh.
        """
        thu_muc_goc = Path(__file__).resolve().parents[2]
        tep_goc = thu_muc_goc / "cau_hinh.yaml"
        if tep_goc.exists():
            return cls.tu_tep(tep_goc)
        tep_hien_hanh = Path("cau_hinh.yaml")
        return cls.tu_tep(tep_hien_hanh)

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh de tai lap ket qua.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen seed.

        Ngoai le:
            Khong co.
        """
        return int(self._du_lieu["du_an"]["seed"])

    @property
    def duong_dan_tep(self) -> Path | None:
        """Tra ve duong dan tep YAML da nap.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path hoac None neu khoi tao tu tu dien.

        Ngoai le:
            Khong co.
        """
        return self._duong_dan_tep

    def lay_duong_dan(self, khoa: str) -> Path:
        """Lay doi tuong Path tu muc duong_dan theo ten khoa.

        Tham so:
            khoa: ten khoa trong muc duong_dan cua cau_hinh.yaml.

        Tra ve:
            Doi tuong Path tuong doi.

        Ngoai le:
            LoiCauHinhError: khi ten khoa khong ton tai trong duong_dan.
        """
        nhom_dd = self._du_lieu["duong_dan"]
        if khoa not in nhom_dd:
            raise LoiCauHinhError(f"Khong tim thay khoa duong dan '{khoa}'.")
        return Path(nhom_dd[khoa])

    def __getitem__(self, khoa: str) -> Any:
        """Cho phep truy cap nhanh tung muc cau hinh bang cu phap chi muc.

        Tham so:
            khoa: ten muc cap mot trong cau_hinh.yaml.

        Tra ve:
            Gia tri tuong ung cua muc cau hinh.

        Ngoai le:
            LoiCauHinhError: khi khoa khong ton tai.
        """
        if khoa not in self._du_lieu:
            raise LoiCauHinhError(f"Muc cau hinh '{khoa}' khong ton tai.")
        return self._du_lieu[khoa]

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong CauHinh.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien ten lop, tep nguon va seed.

        Ngoai le:
            Khong co.
        """
        nguon = str(self._duong_dan_tep) if self._duong_dan_tep else "in-memory"
        return f"CauHinh(tep='{nguon}', seed={self.seed})"
