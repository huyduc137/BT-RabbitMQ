"""Thời khóa biểu (subscriber): thêm môn vào TKB của sinh viên, in danh sách môn.

  python thoi_khoa_bieu.py
  python thoi_khoa_bieu.py --reset
"""
from common import load_state, run_subscriber, save_state, subscriber_args

STATE = "thoi_khoa_bieu"


def main():
    p = subscriber_args("thoi_khoa_bieu", "thoi-khoa-bieu")
    p.add_argument("--reset", action="store_true", help="xoá TKB đã lưu")
    args = p.parse_args()

    tkb = {} if args.reset else load_state(STATE, {})
    save_state(STATE, tkb)

    def handle(e):
        mon = tkb.setdefault(e["ma_sv"], [])
        if e["ma_mon"] not in mon:  # thêm môn là việc tự nhiên idempotent
            mon.append(e["ma_mon"])
            save_state(STATE, tkb)
        print(f"[TKB] SV {e['ma_sv']} thêm {e['ma_mon']} -> danh sách môn: "
              f"{', '.join(mon)}  [mã {e['id'][:8]}]")

    run_subscriber("TKB", args, handle)


if __name__ == "__main__":
    main()
