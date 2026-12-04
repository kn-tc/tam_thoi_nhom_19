# Từ điển dữ liệu 

## 1. Bảng dữ liệu tin đăng bất động sản (`data_public.csv` sau làm sạch)

| Tên cột | Kiểu dữ liệu | Đơn vị | Ý nghĩa | Miền giá trị / Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| `Listing ID` | `str` | Không | Mã định danh duy nhất của tin đăng | Chuỗi số nguyên dương, không trùng lặp |
| `Title` | `str` | Không | Tiêu đề tin rao bán bất động sản | Chuỗi ký tự khác rỗng |
| `Price` | `float64` | Triệu VNĐ | Tổng giá rao bán bất động sản | Số thực dương (`> 0`) |
| `Area` | `float64` | $\text{m}^2$ | Diện tích bất động sản | Số thực dương (`> 0`) |
| `Don_Gia_Trieu_M2` | `float64` | Triệu VNĐ/$\text{m}^2$ | Đơn giá trên một mét vuông (`Price / Area`) | Số thực dương, làm tròn 2 chữ số thập phân |
| `Property Type` | `str` | Không | Loại hình bất động sản | `Nhà riêng`, `Đất`, `Căn hộ chung cư`, `Văn phòng`, `Nhà trọ`, `Khách sạn`, `Kho, nhà xưởng` |
| `Location` | `str` | Không | Địa chỉ chi tiết gốc của bất động sản | Chuỗi địa chỉ tự do |
| `Quan_Huyen` | `str` | Không | Quận/Huyện trích xuất từ `Location` | `TP. Thủ Đức` (gộp Q.2, Q.9, Thủ Đức), `Quận 1`–`Quận 12`, các huyện ngoại thành hoặc `Khong ro` |
| `Province` | `str` | Không | Tên tỉnh/thành phố chuẩn hóa | `"TP. Hồ Chí Minh"` (khóa để liên kết với dữ liệu GSO) |
| `Last Updated Date` | `datetime64` | Ngày giờ | Thời điểm cập nhật tin đăng gần nhất | Định dạng chuẩn `YYYY-MM-DD HH:MM:SS` |

## 2. Bảng dữ liệu thu nhập bình quân đầu người (`V14.28.json` & `V14.30.xlsx` sau làm sạch)

| Tên cột | Kiểu dữ liệu | Đơn vị | Ý nghĩa | Miền giá trị / Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| `Địa phương` | `str` | Không | Tên tỉnh/thành phố thống kê | `"TP. Hồ Chí Minh"` |
| `Năm` | `int64` | Năm | Năm thống kê số liệu | Số nguyên từ `2010` đến `2025` (đã sửa lỗi nhập `2121` -> `2021` và `Sơ bộ 2025` -> `2025`) |
| `Nguồn thu` | `str` | Không | Phân loại nguồn hình thành thu nhập (`V14.28`) | `Tổng số`, `Thu từ tiền lương, tiền công`, `Thu từ nông, lâm nghiệp, thủy sản`, `Thu phi nông, lâm nghiệp, thủy sản`, `Các khoản thu khác` |
| `Nhóm thu nhập` | `str` | Không | Phân tổ 5 nhóm mức sống dân cư (`V14.30`) | `Bình quân chung`, `Nhóm 1` (thấp nhất) đến `Nhóm 5` (cao nhất) |
| `gia_tri` | `float64` | Nghìn VNĐ/người/tháng | Thu nhập bình quân đầu người một tháng theo giá hiện hành | Số thực dương (`> 0`) |