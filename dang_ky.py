"""Đăng ký (publisher): gửi thông báo khi sinh viên đăng ký môn, gửi lại thông báo cũ.

  python dang_ky.py gui SV001 INT3105 3      # gửi thông báo mới
  python dang_ky.py gui-lai <ma-thong-bao>   # gửi lại đúng thông báo cũ (cùng mã)
  python dang_ky.py ds                       # xem các thông báo đã gửi

Đăng ký chỉ biết exchange 'dang-ky', không biết có những subscriber nào.
"""
import argparse
import json
import os
import uuid
from datetime import datetime

import pika

from common import DATA_DIR, EXCHANGE, connect, declare_exchange

LOG = os.path.join(DATA_DIR, "da_gui.jsonl")


def publish(event):
    conn = connect()
    ch = conn.channel()
    declare_exchange(ch)
    ch.confirm_delivery()  # chờ broker xác nhận đã nhận message
    ch.basic_publish(
        exchange=EXCHANGE,
        routing_key="",  # fanout bỏ qua routing key
        body=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        properties=pika.BasicProperties(
            message_id=event["id"],
            content_type="application/json",
            delivery_mode=pika.DeliveryMode.Persistent,  # message persistent
        ),
    )
    conn.close()


def load_log():
    if not os.path.exists(LOG):
        return []
    with open(LOG, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    p = argparse.ArgumentParser(prog="dang_ky")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gui", help="gửi thông báo đăng ký môn mới")
    g.add_argument("ma_sv")
    g.add_argument("ma_mon")
    g.add_argument("so_tin_chi", type=int)
    r = sub.add_parser("gui-lai", help="gửi lại thông báo cũ theo mã")
    r.add_argument("id", help="mã thông báo (có thể gõ vài ký tự đầu)")
    sub.add_parser("ds", help="liệt kê thông báo đã gửi")
    args = p.parse_args()

    if args.cmd == "gui":
        event = {
            "id": str(uuid.uuid4()),
            "ma_sv": args.ma_sv,
            "ma_mon": args.ma_mon,
            "so_tin_chi": args.so_tin_chi,
            "thoi_gian": datetime.now().isoformat(timespec="seconds"),
        }
        publish(event)
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
        print(f"[Đăng ký] Đã gửi {event['id']}: SV {args.ma_sv} đăng ký "
              f"{args.ma_mon} ({args.so_tin_chi} TC)")

    elif args.cmd == "gui-lai":
        found = [e for e in load_log() if e["id"].startswith(args.id)]
        if len(found) != 1:
            raise SystemExit(f"Không tìm thấy đúng một thông báo có mã '{args.id}' "
                             f"(tìm được {len(found)}).")
        event = found[0]
        publish(event)
        print(f"[Đăng ký] Đã GỬI LẠI {event['id']}: SV {event['ma_sv']} "
              f"{event['ma_mon']} ({event['so_tin_chi']} TC)")

    else:
        for e in load_log():
            print(f"{e['id']}  {e['ma_sv']}  {e['ma_mon']}  {e['so_tin_chi']} TC  {e['thoi_gian']}")


if __name__ == "__main__":
    main()
