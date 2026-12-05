# Phan tich Tuong quan Gia nha va Thu nhap tai TP.HCM

## Cau hoi phan tich

> **Với mức thu nhập bình quân tại TP.HCM, một người cần bao nhiêu năm thu nhập tương đương để mua nhà, và con số này khác nhau như thế nào giữa các khu vực (Nội thành – Ngoại thành), loại hình nhà ở (`Căn hộ chung cư`, `Nhà riêng`, `Đất`) và 5 nhóm thu nhập?**

Chỉ số cốt lõi được đo bằng **Số năm thu nhập tương đương (Price-to-Income Ratio — PIR)**:

$$\text{Số năm thu nhập tương đương} = \frac{\text{Giá bất động sản trung vị (triệu VND)}}{\text{Thu nhập bình quân đầu người/năm (triệu VND/năm)}}$$

Trong đó thu nhập bình quân tháng (đơn vị nghìn VND/tháng từ Tổng cục Thống kê — GSO) được quy đổi sang triệu VND/năm bằng công thức `(thu_nhap_thang * 12) / 1000`.

## Nguon du lieu

Dự án kết hợp **3 nguồn dữ liệu độc lập** đặt trong `data/raw/` (chỉ đọc) cùng **1 bảng tra cứu địa bàn** tại `data/external/`:

| Nguồn | Tệp | Định dạng | Quy mô | Nội dung & Giấy phép |
| :--- | :--- | :---: | :---: | :--- |
| Tin đăng bất động sản TP.HCM (09/2025) | `data/raw/data_public.csv` | CSV | 51.304 dòng, 25 cột (~12,9 MB) | Giá chào bán (`triệu VND`), diện tích (`m²`), địa chỉ, loại hình, ngày cập nhật; đã loại thông tin định danh cá nhân (PII); dùng cho mục đích học tập. |
| Thu nhập bình quân theo nguồn thu (GSO) | `data/raw/V14.28.json` | JSON-stat | 60 bản ghi (2010–2025) | Thu nhập bình quân đầu người/tháng tại TP.HCM theo 5 nguồn thu (`nghìn VND/tháng`). Nguồn dữ liệu mở Tổng cục Thống kê Việt Nam (GSO). |
| Thu nhập bình quân theo 5 nhóm thu nhập (GSO) | `data/raw/V14.30.xlsx` | Excel (`.xlsx`) | 72 bản ghi (2010–2025) | Thu nhập bình quân đầu người/tháng tại TP.HCM theo `Bình quân chung` và `Nhóm 1`–`Nhóm 5` (`nghìn VND/tháng`). Nguồn dữ liệu mở GSO. |
| Bảng tra cứu địa giới hành chính TP.HCM 2025 | `data/external/bang_anh_xa_khu_vuc.csv` | CSV | 213 dòng tra cứu | Ánh xạ 22 Quận/Huyện cũ + 185 Phường/Xã/Đặc khu sau sáp nhập 07/2025 sang `Quan_Huyen` và `Khu_Vuc` (`Nội thành` / `Ngoại thành`). |

## Cach chay

### 1. Tạo môi trường ảo và cài đặt phụ thuộc

```bash
python -m venv .venv
# Trên Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Trên macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Chuẩn bị dữ liệu thô

Đặt 3 tệp dữ liệu gốc (từ gói nộp bài) vào đúng thư mục `data/raw/`:
- `data/raw/data_public.csv`
- `data/raw/V14.28.json`
- `data/raw/V14.30.xlsx`

### 3. Chạy toàn bộ chương trình hoặc từng giai đoạn

```bash
# Chạy toàn bộ pipeline (nạp -> làm sạch -> phân tích -> vẽ biểu đồ)
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Hoặc chạy riêng từng giai đoạn
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

### 4. Chạy bộ kiểm thử độc lập (không cần `data/` hay kết nối mạng)

```bash
pytest -q
```

## Cau truc thu muc

```text
Python-for-Data-Science-project/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/                              # Du lieu goc, CHI DOC
|   |-- external/
|   |   `-- bang_anh_xa_khu_vuc.csv       # Bang tra cuu 22 Quan/Huyen & 185 Phuong/Xa 2025
|   |-- interim/                          # Du lieu trung gian sinh ra tu ma
|   `-- processed/                        # Du lieu sach dung cho phan tich
|-- src/
|   `-- ten_goi/
|       |-- __init__.py                   # Xuat 6 ham cong khai bat buoc
|       |-- cau_hinh.py                   # Lop CauHinh doc va kiem tra cau_hinh.yaml
|       |-- lop_co_so.py                  # Lop truu tuong BoNapDuLieu va he thong ngoai le
|       |-- nap.py                        # Cac lop NapCsv, NapJsonStat, NapExcel
|       |-- lam_sach.py                   # Lop BoLamSachBatDongSan va BoHopNhatDuLieu
|       |-- phan_tich.py                  # Lop BoPhanTich tinh PIR va tong hop 3 chieu
|       `-- bieu_do.py                    # Lop BoVeBieuDo xuat 4 hinh PNG (>= 150 dpi)
|-- tests/
|   |-- du_lieu_mau/                      # Tep mau nho < 100 KB cho kiem thu
|   |-- conftest.py
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                             # 4 bieu do PNG
|   |-- bang/                             # 4 bang ket qua CSV
|   |-- tom_tat.json                      # Tong hop so lieu chinh (UTF-8)
|   `-- nhat_ky.log                       # Nhat ky chi tiet lan chay gan nhat
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiDuLieuError` *(và các lớp con `LoiNapDuLieuError`, `ThieuCotError`, `DuLieuRongError`, `LoiCauHinhError`)* | `src/ten_goi/lop_co_so.py` | Định nghĩa hệ thống ngoại lệ riêng kế thừa từ `Exception` cho toàn bộ dự án. |
| `BoNapDuLieu` *(ABC)* | `src/ten_goi/lop_co_so.py` | Quy định giao diện trừu tượng chung cho các bộ nạp dữ liệu từ nhiều định dạng tệp. |
| `NapCsv` | `src/ten_goi/nap.py` | Cài đè `BoNapDuLieu` để đọc tệp dữ liệu bất động sản định dạng CSV. |
| `NapJsonStat` | `src/ten_goi/nap.py` | Cài đè `BoNapDuLieu` để làm sạch ký tự null cuối tệp và làm phẳng JSON-stat của GSO. |
| `NapExcel` | `src/ten_goi/nap.py` | Cài đè `BoNapDuLieu` để đọc bảng Excel gộp ô tiêu đề 2 tầng của GSO sang dạng bảng dọc. |
| `CauHinh` | `src/ten_goi/cau_hinh.py` | Đọc, kiểm tra tính hợp lệ và cung cấp toàn bộ tham số, đường dẫn, ngưỡng lọc từ `cau_hinh.yaml`. |
| `BoLamSachBatDongSan` | `src/ten_goi/lam_sach.py` | Thực hiện làm sạch bất biến bảng BĐS, chuẩn hoá địa bàn Nội/Ngoại thành và đếm 4 chỉ số khuyết tật. |
| `BoHopNhatDuLieu` | `src/ten_goi/lam_sach.py` | Chuẩn hoá bảng thu nhập GSO (sửa năm sai `2121`, `Sơ bộ 2025`), ghép nguồn theo khoá và tính PIR bằng NumPy. |
| `BoPhanTich` | `src/ten_goi/phan_tich.py` | Tổng hợp thống kê mô tả theo loại hình, khu vực, quận/huyện, 5 nhóm thu nhập và rút ra câu trả lời chính. |
| `BoVeBieuDo` | `src/ten_goi/bieu_do.py` | Vẽ và xuất 4 biểu đồ PNG độ phân giải 150 dpi phục vụ trực tiếp cho các vế của câu hỏi nghiên cứu. |

## Quyet dinh lam sach du lieu

### 1. Bảng quyết định xử lý khuyết tật (khớp `thong_ke_lam_sach` và `ket_qua/nhat_ky.log`)

Từ **`51.304`** dòng thô ban đầu → thu được **`40.110`** dòng sạch (tỷ lệ giữ lại 78,2% toàn bộ và 82,3% trong 3 loại hình nhà/đất ở):

| Khuyết tật gặp phải | Cách xử lý (số liệu thực tế) | Lý do chọn cách đó & hệ quả của cách khác |
| :--- | :--- | :--- |
| **Giá trị thiếu (`gia_tri_thieu`: 104 ô)** | Loại bỏ 104 dòng thiếu `Area` (không điền trung bình). | `Area` quyết định trực tiếp `Don_Gia_Trieu_M2` dùng để lọc nhiễu 10x; nếu điền bằng trung bình sẽ làm sai lệch đơn giá, trong khi 104 dòng chỉ chiếm 0,2%. |
| **Loại hình phi nhà ở (2.569 dòng)** | Lọc giữ 3 loại hình trong phạm vi: `Căn hộ chung cư`, `Nhà riêng`, `Đất`; loại `Kho, nhà xưởng`, `Nhà trọ`, `Khách sạn`, `Văn phòng`. | Câu hỏi nghiên cứu nhắm vào nhu cầu mua nhà/đất ở của người dân; giữ lại nhà xưởng/khách sạn sẽ kéo vọt mặt bằng giá và sai bản chất bài toán. |
| **Kiểu/miền giá trị sai & Outlier (`kieu_sai`: 5.959 dòng)** | Loại 9 dòng `Price <= 0` / sai ngày và **5.950 dòng** vi phạm bộ ngưỡng nghiệp vụ Phương án B theo từng loại hình trong `cau_hinh.yaml`. | **Lý do không dùng IQR chung:** Phân phối `Căn hộ chung cư` có ~20,9% tin bị nhập dư số 0 (ví dụ 95 m² ghi 62 tỷ = 652 tr/m²), kéo P75 lên 35 tỷ khiến `Q3 + 1.5*IQR` vọt lên ~82 tỷ và **bỏ lọt hoàn toàn lỗi đơn vị**. Phân tích độ nhạy cho thấy ngưỡng theo loại hình giữ độ ổn định trung vị rất cao (căn hộ hội tụ quanh 4,15–4,2 tỷ, ~57 tr/m²). |
| **Bản ghi trùng (`ban_ghi_trung`: 2.551 dòng)** | Khử trùng lặp theo `Listing ID`, sau đó khử trùng tổ hợp `["Price", "Area", "Location", "Property Type", "Last Updated Date"]`. | Một số môi giới đăng lại cùng một căn nhà dưới nhiều mã tin khác nhau; nếu chỉ khử theo `Listing ID` sẽ bỏ sót 2.551 tin trùng lặp làm lệch phân phối quận/huyện. |
| **Chuẩn hoá danh mục & địa chỉ (`danh_muc_chuan_hoa`: 52.999 ô)** | Chuẩn hoá `Province` (`tp-ho-chi-minh` → `TP. Hồ Chí Minh`), chuẩn hoá `Property Type`, chuyển `Location` sang Unicode **NFC** và dấu thanh kiểu mới (`Hoà` → `Hòa`), gộp `Quận 2/9/Thủ Đức` → `TP. Thủ Đức`. | Khắc phục triệt để lỗi ghép khoá `Province` với GSO và lỗi trộn mã Unicode NFD/NFC (`Gò Vấp` vs `Gò Vấp`) vốn làm tách sai cùng một địa danh thành nhiều nhóm khi `groupby`. |
| **Ký tự lỗi & năm sai ở GSO (`V14.28.json`, `V14.30.xlsx`)** | Loại ký tự null `\x00` cuối tệp JSON; đọc tiêu đề gộp 2 tầng ở Excel; sửa năm `2121` → `2021` và `Sơ bộ 2025` → `2025` (đặt trong `cau_hinh.yaml`). | Nếu không sửa `2121` và `Sơ bộ 2025`, phép ghép `merge` giữa JSON và Excel sẽ mất dữ liệu năm 2021 và 2025 (hai mốc quan trọng nhất). |
| **Khoá địa bàn ngoài TP.HCM (11 dòng)** | Tách chuỗi theo dấu phẩy từ phải sang trái kết hợp bảng tra cứu `data/external/bang_anh_xa_khu_vuc.csv`; đếm và loại 11 dòng lạc tỉnh (VD: `Huyện Ba Vì, Hà Nội`, `Xã Cần Giuộc`). | Nếu dùng regex `re.search` trên toàn chuỗi sẽ nhận nhầm `Đường Bà Huyện Thanh Quan` (Quận 1, Quận 3) thành `Huyện Thanh Quan`; việc tách từ phải sang trái kết hợp bảng tra cứu 185 phường/xã giúp đạt tỷ lệ khớp **99,97%** (chỉ 11 dòng lạc tỉnh bị loại và ghi nhật ký). |

### 2. Bộ ngưỡng lọc Outlier Phương án B (tham số hoá tại `cau_hinh.yaml`)

| Loại hình | `Price` (triệu VND) | `Area` (m²) | `Don_Gia_Trieu_M2` (tr/m²) | Căn cứ nghiệp vụ |
| :--- | :---: | :---: | :---: | :--- |
| **Căn hộ chung cư** | `500` – `100.000` | `20` – `400` | `10` – `350` | Bao phủ từ căn hộ nhỏ/nhà ở xã hội tới penthouse trung tâm (~350 tr/m²); loại sạch tin cho thuê (< 500 tr), bán nguyên sàn (> 400 m²) và lỗi nhập dư số 0 (> 350 tr/m²). |
| **Nhà riêng** | `500` – `200.000` | `15` – `1.000` | `10` – `800` | Bao phủ nhà phố hẻm nhỏ đến biệt thự/nhà mặt tiền lõi Quận 1–Quận 3; loại tin ảo 1 m² hoặc tin cho thuê 13 triệu. |
| **Đất** | `300` – `500.000` | `20` – `10.000` | `1` – `800` | Giữ được cả đất thổ cư nội thành lẫn đất vườn/đất nền ngoại thành tối đa 1 ha (`10.000 m²`); loại bỏ đất dự án khu công nghiệp hàng chục hecta. |

### 3. Tư duy phân chia vùng (`Nội thành` – `Ngoại thành`) và xử lý sáp nhập 07/2025

- **Bối cảnh dữ liệu thực tế:** Dữ liệu `data_public.csv` thu thập vào 09/2025 phản ánh giai đoạn chuyển tiếp địa giới hành chính 2 cấp tại Việt Nam: trong 48.726 tin nhà/đất ở có **26.780 dòng** ghi theo địa danh cũ (`Quận/Huyện/TP. Thủ Đức`) và **21.946 dòng** chỉ ghi `Phường/Xã, TP. Hồ Chí Minh(Mới)` (bao gồm cả khu vực Bình Dương cũ và Bà Rịa - Vũng Tàu cũ sáp nhập vào TP.HCM Mới từ 07/2025). Nếu chỉ dùng regex tìm chữ `Quận/Huyện`, **43,3% dữ liệu sẽ rơi vào `"Khong ro"`**.
- **Quyết định phân nhóm 2 tầng (`Quan_Huyen` & `Khu_Vuc`):**
  - Toàn bộ 185 phường/xã hợp lệ được chuẩn hoá về đúng đơn vị địa bàn gốc qua `data/external/bang_anh_xa_khu_vuc.csv`.
  - **`Nội thành` (21.138 tin sạch):** Gồm 16 Quận nội thành TP.HCM cũ (`Quận 1, 3, 4, 5, 6, 7, 8, 10, 11, 12, Bình Tân, Bình Thạnh, Gò Vấp, Phú Nhuận, Tân Bình, Tân Phú`) + **`TP. Thủ Đức`** (gộp Quận 2, Quận 9, Quận Thủ Đức cũ) — đại diện cho vùng lõi đô thị hoá cao, hạ tầng tập trung.
  - **`Ngoại thành` (18.972 tin sạch):** Gồm 5 Huyện ngoại thành TP.HCM cũ (`Bình Chánh, Cần Giờ, Củ Chi, Hóc Môn, Nhà Bè`) + 2 khu vực mở rộng thuộc `TP. Hồ Chí Minh(Mới)` (`Bình Dương (mở rộng)` và `Bà Rịa - Vũng Tàu (mở rộng)`) — đại diện cho không gian phát triển giãn dân, mặt bằng đơn giá thấp hơn đáng kể và khớp phạm vi số liệu thu nhập GSO `Sơ bộ 2025`.
  - Đồng thời giữ nguyên cột **`Quan_Huyen` chi tiết (24 địa bàn)** để đối chiếu xếp hạng vi mô và phát hiện các hiện tượng cơ cấu sản phẩm (như đất diện tích lớn tại Cần Giờ/Hóc Môn).
- **Quyết định thước đo thống kê & đơn vị tổng quát:**
  - Chọn **Trung vị (Median — P50)** kèm **P25–P75** làm chỉ số chủ đạo thay vì Trung bình cộng (vì giá BĐS lệch phải mạnh).
  - **Chuẩn hoá theo đơn giá `triệu VND/m²` (`Số tháng thu nhập cho 1 m²`):** Khi xét theo tổng giá tin đăng, các lô đất rẫy/đất vườn diện tích lớn (VD: `Huyện Cần Giờ` trung vị `1.001 m²`, `13,0 tr/m²`) bị kéo vọt lên `111,8 năm`, tạo cảm giác "đắt hơn Quận 7" dù đơn giá rẻ hơn nhiều lần. Vì vậy, dự án dùng **`Số tháng thu nhập cho 1 m²`** làm **đơn vị tổng quát** để so sánh công bằng giữa mọi địa bàn & loại hình, đồng thời bổ sung **biểu đồ `h5_so_nam_theo_4_muc_dien_tich.png`** quy đổi theo **4 mốc diện tích tối thiểu pháp lý (`25, 36, 50, 80 m²`)** cấu hình tại `cau_hinh.yaml`:
    - `25 m²`: Sàn tối thiểu căn hộ chung cư (*QCVN 04:2021/BXD* & *Luật Nhà ở 2023*).
    - `36 m²`, `50 m²`, `80 m²`: Hạn mức tách thửa đất ở tối thiểu tại TP.HCM lần lượt cho Khu vực 1 (lõi nội thành), Khu vực 2 (Q7, Q12, Bình Tân, TP. Thủ Đức) và Khu vực 3 (5 huyện ngoại thành) theo *Quyết định 100/2024/QĐ-UBND*.
    - Bên cạnh đó giữ `dien_tich_chuan_m2: 60.0` làm mốc đơn lẻ mặc định trong `tom_tat.json`.

## Ket qua chinh

Toàn bộ các con số dưới đây khớp 100% với tệp `ket_qua/tom_tat.json` và 4 bảng CSV trong `ket_qua/bang/`:

### 1. Bức tranh chung TP.HCM (mốc thu nhập GSO Sơ bộ 2025)
- **Thu nhập bình quân đầu người TP.HCM 2025:** **`7,90 triệu VND/tháng`** (`7.898,91 nghìn VND/tháng` = **`94,79 triệu VND/năm`**).
- **Tổng số tin sạch đưa vào phân tích:** **`40.110` tin** (từ `51.304` tin thô).
- **Đơn vị tổng quát (`1 m²`):** Đơn giá trung vị toàn TP.HCM đạt **`44,80 triệu/m²`** → cần **`5,67 tháng thu nhập/m²`** (tương đương 1 năm thu nhập mua được **`2,12 m²`**).
- **Quy đổi cụ thể diện tích chuẩn `60 m²`:** Cần **`28,36 năm`** thu nhập bình quân (khoảng tứ phân vị P25–P75: **`10,74` – `54,08` năm**).

### 2. Khác biệt theo Loại hình nhà ở và Khu vực (`Nội thành` vs `Ngoại thành`)

| Nhóm phân tích | Số tin | Đơn giá trung vị (`tr/m²`) | Tháng thu nhập / `1 m²` | Số năm cho `60 m²` |
| :--- | ---: | ---: | ---: | ---: |
| **Nhà riêng** *(toàn TP)* | 7.408 | 101,56 | **12,86 tháng/m²** | **64,29 năm** |
| **Căn hộ chung cư** *(toàn TP)* | 7.353 | 57,37 | **7,26 tháng/m²** | **36,31 năm** |
| **Đất** *(toàn TP)* | 25.349 | 25,33 | **3,21 tháng/m²** | **16,04 năm** |
| **Khu vực Nội thành** *(gộp 3 loại)* | 21.138 | 78,12 | **9,89 tháng/m²** | **49,45 năm** |
| **Khu vực Ngoại thành** *(gộp 3 loại)* | 18.972 | 16,57 | **2,10 tháng/m²** | **10,48 năm** |

- **Khoảng cách Nội thành / Ngoại thành:** Áp lực chi phí trên mỗi m² tại **Nội thành** cao gấp **`4,71 lần`** so với **Ngoại thành** (`9,89` so với `2,10 tháng/m²`).
- **Xếp hạng 24 địa bàn chi tiết (không còn méo mó bởi đất rẫy):**
  - Cao nhất: **`Quận 1`** — **`27,50 tháng/m²`** (tương đương **`137,51 năm`** cho căn chuẩn `60 m²`).
  - Thấp nhất: **`Bà Rịa - Vũng Tàu (mở rộng)`** — **`1,20 tháng/m²`** (tương đương **`6,00 năm`** cho `60 m²`).
  - Chênh lệch địa bàn cao nhất / thấp nhất lên tới **`22,92 lần`**. Toàn bộ 17 địa bàn `Nội thành` đều nằm phía trên ngưỡng trung vị TP (`5,67 tháng/m²`), tách biệt rõ ràng với toàn bộ 7 địa bàn `Ngoại thành`.

### 3. Khác biệt theo 5 Nhóm thu nhập GSO (2025 — đơn vị `tháng/m²` & quy đổi `60 m²`)

| Loại hình | Nhóm 1 *(20% thấp nhất)* | Nhóm 2 | Nhóm 3 | Nhóm 4 | Nhóm 5 *(20% cao nhất)* | Tỷ số Nhóm 1 / Nhóm 5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Nhà riêng** | **21,16 tháng/m²** | 16,90 | 13,99 | 11,73 | **7,94 tháng/m²** | **2,66x** |
| **Căn hộ chung cư** | **11,95 tháng/m²** *(59,74 năm / 60 m²)* | 9,54 | 7,90 | 6,63 | **4,49 tháng/m²** *(22,43 năm / 60 m²)* | **2,66x** |
| **Đất** | **5,28 tháng/m²** | 4,21 | 3,49 | 2,93 | **1,98 tháng/m²** | **2,66x** |

- Ngay cả với **Căn hộ chung cư**, `Nhóm 5` cần **`4,49 tháng/m²`** (`22,43 năm` cho `60 m²`), trong khi `Nhóm 1` cần tới **`11,95 tháng/m²`** (`59,74 năm` cho `60 m²` — **gấp `2,66 lần`**).

### 4. Quy đổi theo 4 mốc diện tích tối thiểu pháp lý (`25, 36, 50, 80 m²` — `b5` & `h5`)

| Nhóm phân tích | `25 m²` *(QCVN 04:2021)* | `36 m²` *(Tách thửa KV1)* | `50 m²` *(Tách thửa KV2)* | `80 m²` *(Tách thửa KV3)* |
| :--- | :---: | :---: | :---: | :---: |
| **Toàn TP.HCM** | **11,82 năm** | 17,01 năm | 23,63 năm | 37,81 năm |
| **Căn hộ chung cư** | **15,13 năm** | 21,78 năm | 30,26 năm | 48,41 năm |
| **Nhà riêng** | 26,79 năm | **38,57 năm** | 53,57 năm | 85,71 năm |
| **Đất** | 6,68 năm | 9,62 năm | 13,37 năm | **21,39 năm** |
| **Nội thành** | 20,60 năm | **29,67 năm** | 41,21 năm | 65,93 năm |
| **Ngoại thành** | 4,37 năm | 6,29 năm | 8,74 năm | **13,98 năm** |

### 4. Giới hạn của kết quả
- **Giá chào bán vs giá giao dịch:** `data_public.csv` là giá rao bán (listing price), thường cao hơn giá chốt giao dịch thực tế 5–15% và chưa phân biệt nhà có sổ hồng với nhà dự án hình thành trong tương lai.
- **Thu nhập đầu người vs hộ gia đình & tỷ lệ tiết kiệm:** Chỉ số PIR quy chuẩn tính trên 100% thu nhập bình quân của **1 cá nhân**. Thực tế hộ gia đình 2 người đi làm sẽ giảm một nửa số năm tích luỹ danh nghĩa, nhưng nếu tính theo tỷ lệ tiết kiệm ròng sau chi tiêu (30–40% thu nhập) và lãi suất vay mua nhà, thời gian sở hữu nhà thực tế vẫn rất dài.
- **Mốc 2025 là số liệu Sơ bộ của GSO:** Năm `Sơ bộ 2025` ghi nhận sự thu hẹp đột biến của tỷ số `Nhóm 5 / Nhóm 1` (từ `4,92x` năm 2024 xuống `2,66x` năm 2025) nên cần cập nhật lại khi GSO công bố niên giám chính thức.

## Moi truong

- **Phiên bản Python đã chạy thử:** `Python 3.14.8`
- **Hệ điều hành:** `Windows 11` (64-bit)
- **Thư viện chính (ghim phiên bản trong `requirements.txt`):** `pandas==3.1.2`, `numpy==2.5.5`, `openpyxl==3.1.5`, `PyYAML==6.0.4`, `matplotlib==3.11.2`, `pytest==9.2.0`.
- **Hiệu năng & tái lập:** Toàn bộ lệnh `python chay.py --giai-doan tat-ca` hoàn tất trong ~4,6 giây (không cần kết nối mạng), chạy lại hai lần cho kết quả khớp tuyệt đối với `seed = 4117`; `pytest -q` vượt qua 21/21 ca kiểm thử trong ~3,3 giây.
