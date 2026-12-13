"""Email (subscriber): in "Đã gửi email cho SV..." khi có sinh viên đăng ký môn.

  python email_service.py
"""
from common import run_subscriber, subscriber_args


def handle(e):
    print(f"[Email] Đã gửi email cho SV {e['ma_sv']}: đăng ký thành công môn "
          f"{e['ma_mon']} ({e['so_tin_chi']} TC)  [mã {e['id'][:8]}]")


if __name__ == "__main__":
    args = subscriber_args("email_service", "email").parse_args()
    run_subscriber("Email", args, handle)
