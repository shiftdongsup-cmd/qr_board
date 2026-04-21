import qrcode

# QR A(승선명부): .../boarding/  |  QR B(전하고 싶은 내용): .../exit/
# 예시 도메인 — 배포 후 실제 주소로 바꿔서 각각 QR 이미지를 만드세요.
QR_URL_BOARDING = "https://shiftautotest.pythonanywhere.com/boarding/"
QR_URL_EXIT = "https://shiftautotest.pythonanywhere.com/exit/"

if __name__ == "__main__":
    qrcode.make(QR_URL_BOARDING).save("qr_boarding.png")
    qrcode.make(QR_URL_EXIT).save("qr_exit.png")
    print("Saved qr_boarding.png ->", QR_URL_BOARDING)
    print("Saved qr_exit.png ->", QR_URL_EXIT)