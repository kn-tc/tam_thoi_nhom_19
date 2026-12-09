from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class LoiDuLieuError(Exception):
    """Ngoai le co so cho cac loi xu ly du lieu trong du an."""


class LoiNapDuLieuError(LoiDuLieuError):
    """Phat ra khi khong the doc tep hoac sai dinh dang dau vao."""


class ThieuCotError(LoiDuLieuError):
    """Phat ra khi bang du lieu thieu cac cot bat buoc."""


class DuLieuRongError(LoiDuLieuError):
    """Phat ra khi bang du lieu rong hoac mot cot bat buoc toan gia tri thieu."""


class LoiCauHinhError(LoiDuLieuError):
    """Phat ra khi tep cau hinh khong ton tai, sai cu phap hoac thieu khoa bat buoc."""


class GiaTriKhongHopLeError(LoiDuLieuError):
    """Phat ra khi gia tri dung lam mau so (thu nhap, dien tich) bang 0, am hoac vo han."""


class LoiHopNhatError(LoiDuLieuError):
    """Phat ra khi phep hop nhat sai grain, nhan dong hoac khong tim thay khoa can thiet."""


class BoNapDuLieu(ABC):
    """Lop truu tuong quy dinh giao dien chung cho cac bo nap du lieu.

    Thuoc tinh:
        duong_dan: duong dan toi tep du lieu tho.
    """

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao bo nap voi duong dan tep.

        Tham so:
            duong_dan: duong dan tuong doi toi tep du lieu.

        Tra ve:
            None.

        Ngoai le:
            LoiNapDuLieuError: khi tep khong ton tai.
        """
        self._duong_dan = Path(duong_dan)
        if not self._duong_dan.exists():
            raise LoiNapDuLieuError(f"Khong tim thay tep: {self._duong_dan}")

    @property
    def duong_dan(self) -> Path:
        """Tra ve doi tuong Path cua tep du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path tro toi tep du lieu.

        Ngoai le:
            Khong co.
        """
        return self._duong_dan

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu tep va chuyen ve dang DataFrame.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu pandas DataFrame.

        Ngoai le:
            LoiNapDuLieuError: khi tep hong hoac sai cau truc.
        """

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong bo nap.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop va duong dan tep.

        Ngoai le:
            Khong co.
        """
        return f"{self.__class__.__name__}(duong_dan='{self._duong_dan}')"
