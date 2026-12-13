"""Thống kê sĩ số (subscriber MỚI, dùng cho câu 4): đếm số sinh viên của từng môn.

Thêm chương trình này không phải sửa một dòng nào của dang_ky.py:
nó chỉ tự tạo queue 'thong-ke' và bind vào exchange 'dang-ky'.

  python thong_ke.py
"""
from common import load_state, run_subscriber, save_state, subscriber_args

STATE = "thong_ke"


def main():
    p = subscriber_args("thong_ke", "thong-ke")
    p.add_argument("--reset", action="store_true", help="xoá số liệu đã lưu")
    args = p.parse_args()

    si_so = {} if args.reset else load_state(STATE, {})
    save_state(STATE, si_so)

    def handle(e):
        ds = si_so.setdefault(e["ma_mon"], [])
        if e["ma_sv"] not in ds:  # đếm theo sinh viên nên nhận trùng không đếm 2 lần
            ds.append(e["ma_sv"])
            save_state(STATE, si_so)
        bang = ", ".join(f"{m}: {len(s)}" for m, s in sorted(si_so.items()))
        print(f"[Thống kê] {e['ma_mon']} có {len(ds)} SV. Sĩ số các môn: {bang}")

    run_subscriber("Thống kê", args, handle)


if __name__ == "__main__":
    main()
