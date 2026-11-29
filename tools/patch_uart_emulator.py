"""Pinned Zephyr v4.2.0 simulator-only RX ownership correction.

Do not use on physical drivers. Fail if expected source context differs.
The original upstream commit and resulting diff are archived by CI.
"""
import argparse
from pathlib import Path

from evidence_io import atomic_write, read_bytes


def patch(source):
    if "\r\n" in source:
        if "\n" in source.replace("\r\n", "") or "\r" in source.replace("\r\n", ""):
            raise ValueError("mixed UART emulator source newlines; review upstream revision")
        newline = "\r\n"
    elif "\r" in source:
        raise ValueError("unsupported UART emulator source newlines; review upstream revision")
    else:
        newline = "\n"
    start = source.index("static void uart_emul_rx_stop(")
    end = source.index("static void uart_emul_async_rx_disable_handler(", start)
    original = source[start:end]
    changed = original
    replacements = (
        ("uint8_t *rx_buf = NULL;", "uint8_t *rx_buf = NULL;\n\tuint8_t *rx_buf_next = NULL;"),
        ("rx_buf = data->rx_buf;", "rx_buf = data->rx_buf;\n\t\trx_buf_next = data->rx_buf_next;"),
        ("uart_emul_post_event(dev, &rx_buf_released_event);\n\tuart_emul_simple_event(dev, UART_RX_DISABLED);",
         "uart_emul_post_event(dev, &rx_buf_released_event);\n"
         "\tif (rx_buf_next != NULL) {\n"
         "\t\trx_buf_released_event.data.rx_buf.buf = rx_buf_next;\n"
         "\t\tuart_emul_post_event(dev, &rx_buf_released_event);\n"
         "\t}\n\tuart_emul_simple_event(dev, UART_RX_DISABLED);"),
    )
    for before, after in replacements:
        before = before.replace("\n", newline)
        after = after.replace("\n", newline)
        if changed.count(before) != 1 or after in changed:
            raise ValueError("unexpected UART emulator source; review upstream revision")
        changed = changed.replace(before, after, 1)
    return source[:start] + changed + source[end:]


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("zephyr_root", type=Path)
    args = parser.parse_args(argv)
    root = args.zephyr_root.resolve(strict=True)
    path = (root / "drivers/serial/uart_emul.c").resolve(strict=True)
    if not root.is_dir() or not path.is_relative_to(root) or not path.is_file():
        parser.error("UART source escapes Zephyr root or is not a file")
    atomic_write(path, patch(read_bytes(path).decode("utf-8")))
    return 0


if __name__ == "__main__":
    main()
