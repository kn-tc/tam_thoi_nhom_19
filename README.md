# Phân tích khả năng tiếp cận nhà ở theo thu nhập tại TP.HCM theo địa giới trước sáp nhập năm 2025

## Cau hoi phan tich

> **Giá chào bán nhà ở tháng 9/2025 trong phạm vi TP.HCM trước sáp nhập tương đương bao nhiêu năm thu nhập bình quân đầu người, và chỉ số này khác nhau thế nào theo khu vực, loại hình nhà ở và nhóm thu nhập?**

- **Phạm vi địa lý:** chỉ 22 địa bàn của TP.HCM ngay trước sáp nhập 01/07/2025 (16 quận, TP. Thủ Đức, 5 huyện). Toàn bộ tin thuộc Bình Dương cũ và Bà Rịa – Vũng Tàu cũ bị loại, kể cả tin ghi theo địa chỉ mới "TP. Hồ Chí Minh(Mới)".
- **Nhà ở** gồm `Căn hộ chung cư` và `Nhà riêng`. `Đất` được báo cáo riêng như thị trường bổ trợ, không gộp với nhà ở hoàn thiện.
- **Mẫu số thu nhập:** thu nhập bình quân đầu người/tháng của TP.HCM **năm 2024** (GSO). Đây là PIR dùng giá chào bán 9/2025 và thu nhập năm tham chiếu 2024, **không phải PIR đồng thời năm 2025** (lý do ở mục *Quyet dinh lam sach du lieu*).

Quy ước: `P` = giá chào bán (triệu đồng), `A` = diện tích (m²), `Y` = thu nhập bình quân đầu người/tháng (triệu đồng; số GSO nghìn đồng chia 1.000).

| Chỉ số | Công thức | Diễn giải |
| :--- | :--- | :--- |
| Đơn giá | `P/A` | triệu đồng/m² |
| PIR tổng giá | `median(P) / (12·Y)` | số năm thu nhập tương đương giá của tin đăng điển hình |
| Tháng thu nhập/m² | `median(P/A) / Y` | số tháng thu nhập tương đương 1 m² |
| PIR diện tích chuẩn | `A_ref · median(P/A) / (12·Y)`, `A_ref = 60 m²` | số năm thu nhập theo diện tích giả định |
| Sức mua diện tích | `12·Y / median(P/A)` | số m² tương đương một năm thu nhập |

PIR là một tỷ số quy đổi, **không phải số năm thực tế để mua được nhà** (chưa tính chi tiêu, tiết kiệm, vay, giá giao dịch). `Y` là thu nhập đầu người, không phải lương của một người lao động; năm nhóm thu nhập là ngũ phân vị dân số, không phải nhóm tuổi.

## Nguon du lieu

| Nguồn | Tệp | Định dạng | Quy mô | Nội dung |
| :--- | :--- | :---: | :---: | :--- |
| Tin đăng bán bất động sản TP.HCM (thu thập 30/09/2025, ngày cập nhật 03/05–30/09/2025) | `data/raw/data_public.csv` | CSV | 51.304 dòng × 25 cột, 12,9 MB | Giá chào bán (triệu đồng), diện tích (m²), địa chỉ cấp đường–phường, loại hình, ngày cập nhật. Không có cột tên, số điện thoại, tiêu đề hay mô tả tự do. |
| Thu nhập bình quân đầu người/tháng theo nguồn thu – GSO bảng V14.28 | `data/raw/V14.28.json` | JSON-stat | 60 bản ghi (TP.HCM, 12 năm 2010–2025 × 5 nguồn thu) | nghìn đồng/người/tháng, giá hiện hành |
| Thu nhập bình quân đầu người/tháng theo 5 nhóm thu nhập – GSO bảng V14.30 | `data/raw/V14.30.xlsx` | Excel, tiêu đề gộp ô 2 tầng | 72 bản ghi (12 năm × 6 nhóm) | nghìn đồng/người/tháng; năm 2025 ghi "Sơ bộ 2025" |

- Giấy phép sử dụng cho mục đích học tập: đã được nhóm xác nhận.
- Bảng tra cứu địa bàn (168 đơn vị cấp xã mới → địa bàn lịch sử) nằm trong `cau_hinh.yaml`, mục `pham_vi_dia_ly`, theo Nghị quyết 1685/NQ-UBTVQH15 ngày 16/6/2025.
- Mã băm SHA-256, kích thước và từ điển dữ liệu của từng tệp có trong `tai_lieu/tu_dien_du_lieu.md`.
- Điều kiện mục 3.11: (1) ba nguồn, ghép bằng mã; (2) tệp CSV 12,9 MB ≥ 5 MB; (3) 30.738 dòng sau hợp nhất ≥ 20.000; (4) có đủ 4 khuyết tật; (5) có cột ngày `Last Updated Date`.

## Cach chay

```bash
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell:
# .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Đặt 3 tệp thô (gói nộp bài) vào data/raw/:
#   data/raw/data_public.csv, data/raw/V14.28.json, data/raw/V14.30.xlsx
# Kiểm tra mã băm với bảng trong tai_lieu/tu_dien_du_lieu.md.

pytest -q
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chạy riêng từng giai đoạn (theo thứ tự): `python chay.py --giai-doan nap`, `lam-sach`, `phan-tich`, `bieu-do`. Mỗi giai đoạn in đúng một dòng `[xong] <ten>`; chi tiết ghi ở `ket_qua/nhat_ky.log`. Lệnh chạy từ thư mục gốc kho, không cần mạng, hết khoảng 2–3 giây.

## Cau truc thu muc

```text
tam_thoi_nhom_19/
|-- README.md, PHAN_CONG.md, requirements.txt, cau_hinh.yaml, chay.py, .gitignore
|-- data/
|   |-- raw/          # 3 tệp thô, CHỈ ĐỌC
|   |-- external/     # (trống) bảng tra cứu địa bàn đặt trong cau_hinh.yaml
|   |-- interim/      # bds_sach.csv, gso_thu_nhap_theo_nam.csv, thong_tin_lam_sach.json
|   `-- processed/    # du_lieu_phan_tich.csv, thu_nhap_theo_nam.csv
|-- src/ten_goi/      # __init__, cau_hinh, lop_co_so, nap, lam_sach, phan_tich, bieu_do
|-- tests/            # du_lieu_mau/ (<100 KB), conftest.py, test_*.py
|-- notebooks/1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/         # h1..h4 (PNG, 150 dpi)
|   |-- bang/         # b1..b7 (CSV)
|   |-- tom_tat.json
|   `-- nhat_ky.log
`-- tai_lieu/         # BAO_CAO.pdf, SLIDE.pdf, tu_dien_du_lieu.md
```

Bảng kết quả: `b1` chỉ số theo loại hình × khu vực; `b2` theo quận/huyện × loại hình; `b3` theo nhóm thu nhập × loại hình; `b4` chuỗi thu nhập GSO; `b5` kịch bản diện tích 40/60/80 m²; `b6` luồng lọc dữ liệu; `b7` kiểm tra phạm vi địa lý. Hình: `h1` PIR theo loại hình × khu vực; `h2` đơn giá căn hộ theo quận/huyện; `h3` PIR theo nhóm thu nhập; `h4` chuỗi thu nhập GSO.

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiDuLieuError` và các lớp con `LoiNapDuLieuError`, `ThieuCotError`, `DuLieuRongError`, `LoiCauHinhError`, `GiaTriKhongHopLeError`, `LoiHopNhatError` | `src/ten_goi/lop_co_so.py` | Hệ thống ngoại lệ riêng của dự án, kế thừa từ `Exception`. |
| `BoNapDuLieu` (ABC) | `src/ten_goi/lop_co_so.py` | Quy định giao diện trừu tượng `nap()` chung cho các bộ nạp. |
| `NapCsv` | `src/ten_goi/nap.py` | Đọc tệp CSV (UTF-8, có/không BOM) thành DataFrame. |
| `NapJsonStat` | `src/ten_goi/nap.py` | Làm phẳng JSON-stat của GSO theo thứ tự dimension và bỏ ký tự null cuối tệp. |
| `NapExcel` | `src/ten_goi/nap.py` | Đọc bảng Excel GSO tiêu đề gộp ô hai tầng thành bảng dọc. |
| `CauHinh` | `src/ten_goi/cau_hinh.py` | Đọc và kiểm tra `cau_hinh.yaml`, cung cấp đường dẫn và tham số. |
| `BoAnhXaDiaBan` | `src/ten_goi/lam_sach.py` | Phân loại địa chỉ (cũ hoặc mới) về địa bàn lịch sử TP.HCM, tỉnh cũ, hoặc không xác định/mâu thuẫn. |
| `BoLamSachBatDongSan` | `src/ten_goi/lam_sach.py` | Làm sạch bất biến bảng tin đăng, lọc phạm vi và ghi luồng loại trừ cùng 4 thống kê khuyết tật. |
| `BoHopNhatDuLieu` | `src/ten_goi/lam_sach.py` | Chuẩn hoá và ghép hai bảng GSO, rồi ghép thu nhập năm tham chiếu vào tin đăng theo khoá many-to-one. |
| `BoPhanTich` | `src/ten_goi/phan_tich.py` | Tính các chỉ số giá/thu nhập theo nhóm và rút ra con số trả lời câu hỏi. |
| `BoVeBieuDo` | `src/ten_goi/bieu_do.py` | Vẽ và lưu các biểu đồ PNG phục vụ từng vế của câu hỏi. |

Kế thừa: `NapCsv`, `NapJsonStat`, `NapExcel` cài đè `BoNapDuLieu.nap()`. Quan hệ chứa: `BoLamSachBatDongSan` nhận `CauHinh` và `BoAnhXaDiaBan`; `BoVeBieuDo` nhận `CauHinh` và `BoPhanTich`. Phương thức đặc biệt: `__repr__`, `__len__`, `__getitem__` (`CauHinh`). Phương thức tĩnh/lớp: `BoAnhXaDiaBan.chuan_hoa_chuoi`, `BoHopNhatDuLieu.chuan_hoa_nam`, `BoPhanTich.tinh_chi_so`, `CauHinh.tu_tep`.

## Quyet dinh lam sach du lieu

Luồng loại trừ (`ket_qua/bang/b6_luong_loc_du_lieu.csv`). Các bước nối tiếp nhau nên không đếm trùng: **51.304 − 20.566 = 30.738** tin.

| Bước | Vào | Loại | Ra |
| :--- | ---: | ---: | ---: |
| Thiếu giá trị ở cột cốt lõi | 51.304 | 104 | 51.200 |
| Sai kiểu/miền (giá hoặc diện tích ≤ 0, ngày sai) | 51.200 | 18 | 51.182 |
| Loại hình ngoài phạm vi (kho, nhà trọ, khách sạn, văn phòng) | 51.182 | 2.560 | 48.622 |
| Ngoài địa giới: Bình Dương cũ | 48.622 | 8.192 | 40.430 |
| Ngoài địa giới: Bà Rịa – Vũng Tàu cũ | 40.430 | 2.775 | 37.655 |
| Ngoài địa giới: tỉnh khác | 37.655 | 14 | 37.641 |
| Cách ly: địa chỉ không xác định | 37.641 | 0 | 37.641 |
| Cách ly: địa chỉ mâu thuẫn | 37.641 | 61 | 37.580 |
| Bản ghi trùng | 37.580 | 2.070 | 35.510 |
| Ngoài ngưỡng nghiệp vụ | 35.510 | 4.772 | 30.738 |
| Không khớp khoá thu nhập GSO | 30.738 | 0 | 30.738 |

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| Giá trị thiếu (`gia_tri_thieu` = 104 ô, đều ở `Area`) | Loại 104 dòng, không điền. | Diện tích là mẫu số của đơn giá; điền trung bình sẽ tạo đơn giá giả. 104 dòng chỉ chiếm 0,2%. |
| Kiểu/miền sai (`kieu_sai` = 18 dòng) | Ép số, ép ngày theo `%d/%m/%Y %H:%M`; loại dòng có giá/diện tích ≤ 0 hoặc ngày không hợp lệ. | Giá trị ≤ 0 làm đơn giá và PIR vô nghĩa. Giữ lại sẽ gây chia cho 0. |
| Bản ghi trùng (`ban_ghi_trung` = 2.070 dòng) | Khử trùng theo `Listing ID`, sau đó theo tổ hợp `Price, Area, Location, Property Type, Last Updated Date`. | Một tin có thể được đăng lại dưới mã khác. Dữ liệu không có tiêu đề/mô tả nên khoá nội dung có thể gộp nhầm hai căn giống hệt nhau; chấp nhận rủi ro nhỏ này thay vì đếm lặp. |
| Danh mục chưa chuẩn hoá (`danh_muc_chuan_hoa` = 52.999 ô) | `Province` → `TP. Hồ Chí Minh`; cắt khoảng trắng `Property Type`; `Location` → Unicode NFC, dấu thanh kiểu mới, gọn khoảng trắng. | Nếu không chuẩn hoá, cùng một địa danh sẽ bị tách thành nhiều nhóm khi `groupby`, và khoá ghép với GSO không khớp. |
| Địa chỉ theo hai hệ địa giới | Phân loại bằng `BoAnhXaDiaBan`: ưu tiên quận/huyện ghi tường minh (Quận 2/9/Thủ Đức → TP. Thủ Đức); nếu không có thì tra tên phường/xã mới (168 đơn vị). Địa chỉ ghi TP.HCM cũ mà chỉ có tên phường, nếu tên đó cũng là phường cũ của quận khác (An Phú, Tân Phú, Tân Thành, Long Hòa, Phú Mỹ) thì gắn **mâu thuẫn** và cách ly. | Cột `Province` không phân biệt được (mọi dòng đều là `tp-ho-chi-minh`). Lọc theo hậu tố "(Mới)" sẽ lọt 939 tin không ghi quận, trong đó có tin Bình Dương cũ. Mỗi tin cách ly đều được đếm trong `b6`/`b7`, không gán mặc định vào ngoại thành. |
| Giá trị ngoại lai | Ngưỡng theo loại hình, biên tính là khoảng đóng `[min, max]` (`cau_hinh.yaml`): căn hộ 10–350 tr/m², nhà riêng 10–800, đất 1–800, kèm ngưỡng giá và diện tích. | IQR chung cho cả bảng bỏ lọt lỗi nhập dư số 0 ở căn hộ vì phân phối lệch phải. Tin vượt ngưỡng được loại vì nằm ngoài miền nghiệp vụ, chưa được kiểm chứng là lỗi nhập liệu. |
| Năm sai và trạng thái sơ bộ ở GSO | Sửa `2121` → `2021` (cấu hình). Bằng chứng: cột nằm giữa 2020 và 2022, và Bình quân chung 6.007,58 trùng "Tổng số" năm 2021 của V14.28.json. Gắn `Trang_Thai = Sơ bộ` cho 2025. | Không sửa thì phép ghép outer giữa hai nguồn tách 2021 thành hai dòng mồ côi. |
| Chọn năm thu nhập | Dùng **2024**, không dùng 2025. | Theo các bản tin trích thông cáo Khảo sát mức sống 2025 của GSO (7/2026), số liệu 2025 được công bố theo 34 tỉnh sau sáp nhập. Nhóm chưa đọc được metadata gốc để xác minh số 2025 trong tệp thuộc địa giới cũ. Năm 2024 được khảo sát trước sáp nhập nên chắc chắn theo địa giới cũ. Không tự suy thu nhập địa giới cũ từ số địa giới mới. |
| Ghép thu nhập | Pivot GSO về grain (địa phương, năm); ghép `many_to_one` với chỉ báo; kiểm tra số dòng trước = sau. | Mỗi tin nhận đúng 1 dòng thu nhập, không nhân 5 dòng theo nhóm thu nhập. |
| Thông tin định danh | Tệp thô không có tên, điện thoại, tiêu đề, mô tả. Cột `Latitude`, `Longitude` bị loại khỏi mọi đầu ra. | Tọa độ không cần cho phân tích và có thể chỉ tới vị trí từng bất động sản. |

## Ket qua chinh

Mọi số dưới đây khớp `ket_qua/tom_tat.json` và `ket_qua/bang/`. Thu nhập tham chiếu: **Y = 7,11 triệu đồng/người/tháng** (GSO 2024, 85,27 triệu/năm). Mẫu: **30.738 tin**.

**1. Theo loại hình (toàn phạm vi TP.HCM cũ, `b1`/`h1`)**

| Loại hình | Số tin | Giá trung vị (tr) | PIR tổng giá (năm), P25–P75 | Đơn giá trung vị (tr/m²) | Tháng thu nhập/m² | PIR 60 m² (năm) |
| :--- | ---: | ---: | :---: | ---: | ---: | ---: |
| Căn hộ chung cư | 7.310 | 4.200 | **49,26** (31,08–87,96) | 57,45 | 8,09 | 40,43 |
| Nhà riêng | 6.237 | 8.400 | **98,51** (66,61–173,57) | 112,00 | 15,76 | 78,81 |
| Đất (bổ trợ) | 17.191 | 8.000 | 93,82 (45,74–234,55) | 42,00 | 5,91 | 29,55 |

Một năm thu nhập bình quân tương đương **1,48 m²** căn hộ. Đơn giá nhà riêng tính trên **m² đất** (`Area` ≈ rộng × dài ở 84% tin có kích thước, trung vị 3 tầng) nên không so sánh trực tiếp với m² sàn căn hộ. Đơn giá đất chưa gồm chi phí xây dựng.

**2. Nội thành và ngoại thành trong cùng loại hình (`b1`)**

| Loại hình | PIR nội thành (n) | PIR ngoại thành (n) | Đơn giá nội / ngoại |
| :--- | :---: | :---: | :---: |
| Căn hộ chung cư | 51,60 năm (6.463) | 36,36 năm (847) | 1,41 lần |
| Nhà riêng | 100,86 năm (5.725) | 64,50 năm (512) | 3,00 lần |
| Đất (bổ trợ) | 129,00 năm (8.929) | 63,09 năm (8.262) | 4,88 lần |

Khoảng cách phụ thuộc mạnh vào loại hình: chỉ 1,41 lần với căn hộ nhưng 3,00 lần với nhà riêng. Các tỷ số này phản ánh cả khác biệt sản phẩm (ví dụ diện tích trung vị nhà riêng ngoại thành 138,5 m² so với 76 m² ở nội thành), nên **không phải tác động riêng của vị trí**.

**3. Theo quận/huyện, cùng loại hình căn hộ (`b2`/`h2`)**: 19 quận/huyện có ≥ 30 tin căn hộ. Đơn giá trung vị cao nhất ở **Quận 1 (178,50 tr/m²)**, thấp nhất ở **Huyện Bình Chánh (35,96 tr/m²)**, chênh **4,96 lần**. Huyện Nhà Bè (ngoại thành) có đơn giá căn hộ cao hơn TP. Thủ Đức, Quận Tân Bình và Quận 5. 10 tổ hợp quận × loại hình có dưới 30 tin được đánh dấu `du_mau = False` trong `b2`.

**4. Theo 5 nhóm thu nhập (`b3`/`h3`)**: với căn hộ, PIR tổng giá là **118,68 năm** cho Nhóm 1 (2,95 tr/tháng) và **24,12 năm** cho Nhóm 5 (14,51 tr/tháng). Tỷ số thu nhập Nhóm 5 / Nhóm 1 năm 2024 là **4,92**. Đây chỉ là tỷ số thu nhập, nên khoảng cách PIR giữa hai nhóm như nhau ở mọi loại hình. Nhà riêng: 237,37 năm (Nhóm 1) và 48,24 năm (Nhóm 5).

**Giới hạn của kết quả**
- Chỉ có **giá chào bán**, không có giá giao dịch. Mẫu tin đăng của một trang trong một thời điểm không đại diện cho toàn bộ thị trường. Không ước lượng chênh lệch giá rao – giá giao dịch.
- PIR dùng thu nhập năm 2024 với giá 9/2025 (lệch thời điểm). `Y` là bình quân toàn TP.HCM cũ, chỉ dùng làm chuẩn tham chiếu cho từng quận/huyện, không phải thu nhập của cư dân quận/huyện đó.
- Thu nhập GSO 2025 (sơ bộ) cho tỷ số Nhóm 5/Nhóm 1 giảm từ 4,92 xuống 2,66. Bình quân 5 nhóm vẫn khớp bình quân chung ở cả hai năm (7.111 so với 7.106; 7.903 so với 7.899), nhưng chưa xác minh được địa giới nên không dùng.
- Ánh xạ phường/xã mới về quận/huyện cũ theo đơn vị chính của mỗi phường mới. Một số phường mới gồm phần của nhiều quận cũ nên `Quan_Huyen` của tin dùng địa chỉ mới là xấp xỉ. Kiểm chứng bằng tên đường: 84 đơn vị đối chiếu được, không đơn vị nào có cỡ mẫu > 4 bị lệch.
- Không có dữ liệu theo tuổi, nên không suy rộng sang người trẻ. Không có kiểm định thống kê (ngoài phạm vi đồ án).
- Kịch bản 40/60/80 m² (`b5`) là giả định minh hoạ, không phải chuẩn pháp lý.

## Moi truong

- Python **3.14.8**; đã chạy thử trên macOS 26 (Darwin 25.5, arm64) với môi trường ảo dựng mới từ `requirements.txt`.
- Thư viện chính (ghim `==` trong `requirements.txt`): `pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `openpyxl==3.1.5`, `PyYAML==6.0.4`, `pytest==9.2.0`.
- `pytest -q`: 33 ca kiểm thử đạt. `python chay.py --giai-doan tat-ca`: mã thoát 0, khoảng 2 giây. Hai lần chạy cho bảng, hình và `tom_tat.json` giống hệt nhau (trừ `thoi_gian_chay_giay`); `seed = 4117` (pipeline không có bước ngẫu nhiên). `data/raw/` không đổi byte nào sau khi chạy.
