"""What people write in Vietnamese chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("vi"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("iphone 13 128gb", "mười ba, một trăm hai mươi tám ghi ga bai"),
        ("Đã bán 13 500 vé", "mười ba nghìn năm trăm vé"),
        ("Hợp đồng số 125/HĐ-2024", "một trăm hai mươi lăm trên HĐ hai nghìn"),
        ("Lấy 50 : 6 thì được 8 dư 2, còn 48 : 6 = 8", "năm mươi chia sáu thì được"),
        ("diện tích bao nhiêu cm2?", "bao nhiêu xăng ti mét vuông?"),
        ("video và cái kết P1", "phần một"),
        ("Nhà ở P5, Q3", "phường năm, quận ba"),
        ("làm từ t2-t6", "từ thứ hai đến thứ sáu"),
        ("hẹn 5r chiều", "năm rưỡi chiều"),
        ("sn t 22/9 nhé", "Sinh nhật tao ngày hai mươi hai tháng chín"),
        ("Bố sn 1965", "sinh năm một nghìn chín trăm sáu mươi lăm"),
        ("Đường dây 500kV", "năm trăm ki lô vôn"),
        ("Giá xăng RON 95-III", "chín mươi lăm ba"),
        ("ID phòng 845 221 903", "tám bốn năm, hai hai một, chín không ba"),
        ("Alo 123, nghe rõ không", "một hai ba"),
        ("Chuyến bay VN 213", "VN hai một ba"),
        ("Tập đoàn có mặt ở VN", "Việt Nam"),
        ("Vòng 1/8 đá thứ bảy", "Vòng một phần tám"),
        ("Bé 5t đi học", "năm tuổi"),
        ("Xe tải 5t chở gạo", "năm tấn"),
        ("Ăn 7g muối", "bảy gam"),
        ("hiệp 1 dẫn 0-1", "không một"),
        ("Phim dài 1:45:30", "một giờ bốn mươi lăm phút ba mươi giây"),
        ("Vua Louis XIV", "mười bốn"),
        ("Vitamin C và áo size M", "Vitamin C và áo size M"),
        ("a ơi mai e tới", "Anh ơi mai em tới"),
        ("Cho a = 5 và b = 7", "Cho a bằng năm và b bằng bảy"),
        ("Tỷ giá USD 25.480 (+30đ)", "(cộng ba mươi đồng)"),
        ("Phòng tập mở 24/7", "hai mươi tư trên bảy"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("vào tối thứ Hai 16/1.", "thứ Hai ngày mười sáu tháng một"),
        ("ngày 24/09/2013 (20/08 Quý Tỵ)", "(ngày hai mươi tháng tám Quý Tỵ)"),
        ("từ 10.1 đến 12.1.2024", "ngày mười tháng một đến ngày mười hai tháng một năm"),
        ("ngày 23−11−2013", "ngày hai mươi ba tháng mười một năm"),
        ("Từ ngày 29-31.12.2012", "hai mươi chín đến ba mươi mốt tháng mười hai năm"),
        ("vào quý 1-2016", "vào quý một năm"),
        ("- 11h00: Quý khách dùng bữa", "mười một giờ: Quý"),
        ("Điện thoại: (+84) 906 765 092", "cộng tám bốn, chín không sáu"),
        ("Điện thoại: 08.3970.7175", "không tám, ba chín bảy không"),
        ("$19,662 + (số người x $5,075) = tổng số", "x năm nghìn không trăm bảy mươi lăm đô la)"),
        ("tổng diện tích 1.200 m2, đẹp", "một nghìn hai trăm mét vuông"),
        ("Bộ GD&ĐT và Sở KH & ĐT", "Bộ giáo dục và đào tạo và Sở kế hoạch và đầu tư"),
        ("Chỉ số S&P 500", "S và P năm trăm"),
        ("ĐT nữ Việt Nam thắng", "đội tuyển nữ Việt Nam"),
        ("ĐT: 0912 345 678", "điện thoại: không chín"),
        ("BCH TƯ Đảng", "BCH trung ương Đảng"),
        ("BTC giải đấu thông báo", "ban tổ chức giải đấu"),
        ("ở Quận 9 (TP HCM)", "(Thành phố Hồ Chí Minh)"),
        ("kết quả XSMT hôm nay", "xổ số miền Trung"),
        ('phim "Detective K 3" hay', '"Detective K ba" hay'),
        ("2/ Chế biến", "Hai. Chế biến"),
        ("Tháng 8.2018, Gojek", "Tháng tám năm hai nghìn"),
        ("Điều 18,19 Thông tư", "Điều mười tám, mười chín"),
        ("Hãy biết! (Mát-thêu 9:30)", "chín câu ba mươi"),
        ("Ngày 11/11/Tân Sửu", "tháng mười một năm Tân Sửu"),
        ("Hotline: (04) 3 987 1680", "không bốn, ba, chín tám bảy"),
        ("UBND H. Bình Chánh", "huyện Bình Chánh"),
    ],
)
def test_web_pages(reader, text, part):
    said = reader.read(text)
    assert part.lower() in said.lower()


@pytest.mark.parametrize(
    "text",
    [
        "You can invite me a coffee",
        "Nhiều người e ngại",
        "TƯ DUY NGÔN NGỮ",
        "Giá BTC và Bitcoin giảm",
        "a. Khái niệm chung",
        "H.Bình",
        "William H. Thomas",
        "Tiền đạo Paris SG",
        "count=fdatasync",
    ],
)
def test_words_that_only_look_like_short_forms_stay(reader, text):
    assert reader.read(text) == text


def test_addresses_of_pages_and_mail_stay(reader):
    text = "Xem https://vidu.vn/2024/12 hoặc viết tới hop24@vidu.vn"
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("number", "said"),
    [
        ("10", "mười"),
        ("15", "mười lăm"),
        ("21", "hai mươi mốt"),
        ("101", "một trăm linh một"),
        ("1.010", "một nghìn không trăm mười"),
        ("1.000.005", "một triệu không trăm linh năm"),
        ("2.000.000.000", "hai tỷ"),
    ],
)
def test_counts(reader, number, said):
    assert reader.read(f"Có {number} người") == f"Có {said} người"


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("nhà cái W88", "W tám tám"),
        ("nhà cái Win123 Club", "một hai ba"),
        ("chọn 5L/6L", "năm lít, sáu lít"),
        ("từ 1.7 đến 15.8", "một tháng bảy"),
        ("kích thước 800MM", "tám trăm mi"),
        ("điện 50/60Hz", "năm mươi, sáu mươi"),
        ("khách sạn 5*", "năm sao"),
        ("P. 1203", "một hai không ba"),
        ("Thg 9 24, 2021", "tháng chín"),
        ("sơ đồ 1-0-2", "một không hai"),
    ],
)
def test_units_dates_codes_and_scores(reader, text, part):
    assert part in reader.read(text)
