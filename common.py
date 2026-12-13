"""Phần dùng chung cho publisher và các subscriber."""
import json
import os
import sys

import pika

# In tiếng Việt ra console Windows không bị lỗi font, và in ngay (không đệm).
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

EXCHANGE = "dang-ky"  # exchange kiểu fanout: kênh vào của publisher
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def connect():
    host = os.getenv("RABBIT_HOST", "localhost")
    return pika.BlockingConnection(pika.ConnectionParameters(host=host))


def declare_exchange(ch):
    ch.exchange_declare(exchange=EXCHANGE, exchange_type="fanout", durable=True)


# ---------- Lưu trạng thái ra file để tắt/bật lại không mất ----------

def load_state(name, default):
    path = os.path.join(DATA_DIR, f"{name}.json")
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_state(name, state):
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, f"{name}.json")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)  # ghi nguyên tử


# ---------- Khung chung cho subscriber ----------

def subscriber_args(prog, default_queue):
    import argparse

    p = argparse.ArgumentParser(prog=prog)
    p.add_argument("--queue", default=default_queue,
                   help=f"tên queue riêng (mặc định: {default_queue}). "
                        "Cho nhiều chương trình dùng chung một tên để thử câu 2.")
    p.add_argument("--temp", action="store_true",
                   help="dùng queue tạm (exclusive, tự xoá khi tắt) thay vì queue durable: "
                        "để thử câu 3, khi tắt sẽ mất message")
    return p


def run_subscriber(name, args, handle):
    """Tạo queue, gắn (bind) vào exchange, nhận message với ack thủ công.

    handle(event) xử lý một sự kiện đã giải mã JSON. Chỉ ack SAU khi handle
    chạy xong: nếu chương trình chết giữa chừng thì RabbitMQ giao lại.
    """
    conn = connect()
    ch = conn.channel()
    declare_exchange(ch)

    if args.temp:
        # Queue do server đặt tên, xoá khi ngắt kết nối -> tắt là mất message.
        q = ch.queue_declare(queue="", exclusive=True).method.queue
    else:
        # Queue durable: còn nguyên khi subscriber tắt hoặc RabbitMQ khởi động lại.
        q = ch.queue_declare(queue=args.queue, durable=True).method.queue
    ch.queue_bind(queue=q, exchange=EXCHANGE)
    ch.basic_qos(prefetch_count=1)

    def on_message(ch, method, props, body):
        try:
            event = json.loads(body)
            for key in ("id", "ma_sv", "ma_mon", "so_tin_chi"):
                event[key]
        except (ValueError, KeyError, TypeError):
            print(f"[{name}] Message hỏng, bỏ qua: {body!r}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return
        handle(event)
        ch.basic_ack(delivery_tag=method.delivery_tag)

    ch.basic_consume(queue=q, on_message_callback=on_message, auto_ack=False)
    kind = "tạm (exclusive)" if args.temp else "durable"
    print(f"[{name}] Đang nghe queue '{q}' ({kind}). Ctrl+C để thoát.")
    try:
        ch.start_consuming()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            conn.close()
        except Exception:
            pass
