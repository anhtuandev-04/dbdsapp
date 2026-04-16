# Giới thiệu
Ứng dụng **"Hệ quản trị CSDL đơn giản - Quản lý Sinh viên"** là một phần mềm mô phỏng hệ quản trị cơ sở dữ liệu dựa trên ngôn ngữ Python. Tích hợp cấu trúc dữ liệu **B-Tree (Bậc 3)** để làm chỉ mục (index), phần mềm chú trọng vào việc tối ưu hóa hiệu suất của các thao tác tìm kiếm, thêm, sửa, xóa dữ liệu. Giao diện chương trình được thiết kế trực quan, dễ sử dụng bằng thư viện **PyQt6**.

# Các tính năng thiết yếu
- **Quản lý Sinh viên (CRUD):** Cho phép người dùng Thêm, Sửa, Xoá và Liệt kê toàn bộ thông tin sinh viên bao gồm: Mã SV, Họ Tên, Giới tính, Ngày sinh, Ngành học, Lớp, Điểm TB.
- **Tìm kiếm vận hành qua B-Tree:** Hỗ trợ tìm kiếm nhanh chóng qua "Mã SV" hoặc "Họ và Tên", tận dụng triệt để sức mạnh của cây chỉ mục.
- **Trực quan hoá Cây B-Tree:** Thể hiện rõ rệt sự phân bố của 2 hệ thống cây phụ trách chỉ mục Mã SV và Họ Tên. Cấu trúc cây tự động thay đổi trực tiếp ngay trên màn hình qua mỗi tác vụ thêm/xóa.
- **Nhật ký hệ thống:** Cửa sổ log ghi rõ mọi hoạt động, thay đổi đã được thực thi và cách hệ thống xử lý bên trong index.
- **Dữ liệu mẫu:** Nút trên thanh công cụ cho phép tải ngay 10 khối dữ liệu định sẵn để thao tác test trải nghiệm dễ dàng. 

# Yêu cầu hệ thống
- Môi trường chạy cài đặt sẵn **Python 3.x**.
- Bạn cần cài đặt thư viện giao diện PyQt6: 
  ```bash
  pip install PyQt6
  ```

# Hướng dẫn sử dụng cơ bản
1. **Khởi động chương trình**
   Ở cửa sổ Terminal/Command Prompt trong thư mục gốc của chương trình, chạy lệnh:
   ```bash
   python main.py
   ```
2. **Thêm mới sinh viên**
   - Nhập đầy đủ thông tin (Bắt buộc phải có thẻ Mã SV và Họ Tên) vào vùng "Thông tin Sinh viên" ở góc trên bên trái.
   - Nhấn nút **Thêm** (hoặc dùng biểu tượng "+" trên Toolbar). 
3. **Sửa / Xoá sinh viên**
   - Trực tiếp click chọn một sinh viên hiện có trên Bảng dữ liệu chính, thông tin thuộc dòng đó sẽ tự nhảy lên các ô nhập liệu.
   - Đổi giá trị tại các ô thông tin sau đó bấm nút **Sửa**.
   - Nếu muốn loại bỏ sinh viên đang chọn, bấm nút **Xoá**.
4. **Thao tác tìm kiếm**
   - Tuỳ chọn tìm theo loại khóa thông qua danh sách thả xuống ở hộp "Tìm kiếm" góc trên bên phải.
   - Gõ khóa hoặc từ cần tìm, nhận định kết quả lập tức khi nhấn phím `Enter` hoặc click vào nút **Tìm kiếm**.
   - Nút kết quả hợp lệ sẽ có màu vàng sáng ở trên sơ đồ cây trực quan phía dưới. 
