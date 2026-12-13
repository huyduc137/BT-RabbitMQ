"""Học phí (subscriber): cộng số tín chỉ × đơn giá, in tổng tiền của sinh viên.

  python hoc_phi.py              # idempotent: bỏ qua thông báo đã xử lý (theo mã)
  python hoc_phi.py --no-dedup   # KHÔNG chống trùng: để thử câu 5
  python hoc_phi.py --reset      # xoá trạng thái đã lưu rồi chạy
"""
from common import load_state, run_subscriber, save_state, subscriber_args

DON_GIA = 500_000  # đồng / tín chỉ (tự chọn)
STATE = "hoc_phi"


def main():
    p = subscriber_args("hoc_phi", "hoc-phi")
    p.add_argument("--no-dedup", action="store_true",
                   help="tắt chống trùng: gửi lại một thông báo sẽ bị cộng 2 lần")
    p.add_argument("--reset", action="store_true", help="xoá tổng tiền đã lưu")
    args = p.parse_args()

    state = {"tong": {}, "da_xu_ly": []}
    if not args.reset:
        state = load_state(STATE, state)
    save_state(STATE, state)
    da_xu_ly = set(state["da_xu_ly"])

    def handle(e):
        if not args.no_dedup and e["id"] in da_xu_ly:
            print(f"[Học phí] Bỏ qua thông báo trùng {e['id'][:8]} "
                  f"(SV {e['ma_sv']} {e['ma_mon']}). Tổng vẫn là "
                  f"{state['tong'].get(e['ma_sv'], 0):,} đ")
            return
        tien = e["so_tin_chi"] * DON_GIA
        state["tong"][e["ma_sv"]] = state["tong"].get(e["ma_sv"], 0) + tien
        da_xu_ly.add(e["id"])
        state["da_xu_ly"] = sorted(da_xu_ly)
        # Lưu tổng tiền và mã đã xử lý cùng một lần ghi, trước khi ack.
        save_state(STATE, state)
        print(f"[Học phí] SV {e['ma_sv']} + {e['ma_mon']}: {e['so_tin_chi']} TC × "
              f"{DON_GIA:,} = {tien:,} đ -> tổng {state['tong'][e['ma_sv']]:,} đ  "
              f"[mã {e['id'][:8]}]")

    mode = "TẮT chống trùng" if args.no_dedup else "có chống trùng"
    print(f"[Học phí] Đơn giá {DON_GIA:,} đ/TC, {mode}.")
    run_subscriber("Học phí", args, handle)


if __name__ == "__main__":
    main()
