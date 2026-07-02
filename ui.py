
from __future__ import annotations

import logging
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

from bot.client import BinanceAPIError, BinanceClientError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import build_order_payload
from bot.validators import ValidationError


logger = logging.getLogger(__name__)


class TradingBotUI:
    """Small desktop UI that reuses the same order and API layers as the CLI."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Binance Futures Testnet Trading Bot")
        self.root.geometry("760x620")
        self.root.minsize(720, 580)

        self.symbol_var = tk.StringVar(value="BTCUSDT")
        self.side_var = tk.StringVar(value="BUY")
        self.type_var = tk.StringVar(value="MARKET")
        self.quantity_var = tk.StringVar(value="0.001")
        self.price_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Ready")

        self._build_layout()
        self._toggle_price_state()

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(container, text="Binance Futures Testnet Order", font=("Segoe UI", 16, "bold"))
        title.pack(anchor=tk.W, pady=(0, 12))

        form = ttk.LabelFrame(container, text="Order Input", padding=12)
        form.pack(fill=tk.X)

        self._add_entry(form, "Symbol", self.symbol_var, 0)
        self._add_combo(form, "Side", self.side_var, ["BUY", "SELL"], 1)
        self._add_combo(form, "Order Type", self.type_var, ["MARKET", "LIMIT"], 2)
        self._add_entry(form, "Quantity", self.quantity_var, 3)
        self.price_entry = self._add_entry(form, "Price (LIMIT only)", self.price_var, 4)

        self.type_var.trace_add("write", lambda *_: self._toggle_price_state())

        button_row = ttk.Frame(container)
        button_row.pack(fill=tk.X, pady=12)

        self.place_button = ttk.Button(button_row, text="Place Order", command=self._start_place_order)
        self.place_button.pack(side=tk.LEFT)

        ttk.Button(button_row, text="Clear Output", command=self._clear_output).pack(side=tk.LEFT, padx=(8, 0))

        ttk.Label(button_row, textvariable=self.status_var).pack(side=tk.RIGHT)

        output_frame = ttk.LabelFrame(container, text="Order Request Summary / Response", padding=12)
        output_frame.pack(fill=tk.BOTH, expand=True)

        self.output = tk.Text(output_frame, height=20, wrap=tk.WORD)
        self.output.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(output_frame, orient=tk.VERTICAL, command=self.output.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.output.configure(yscrollcommand=scrollbar.set)

    def _add_entry(self, parent: ttk.Frame, label: str, variable: tk.StringVar, row: int) -> ttk.Entry:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, pady=5)
        entry = ttk.Entry(parent, textvariable=variable, width=32)
        entry.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=(12, 0))
        parent.columnconfigure(1, weight=1)
        return entry

    def _add_combo(self, parent: ttk.Frame, label: str, variable: tk.StringVar, values: list[str], row: int) -> ttk.Combobox:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, pady=5)
        combo = ttk.Combobox(parent, textvariable=variable, values=values, state="readonly", width=29)
        combo.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=(12, 0))
        return combo

    def _toggle_price_state(self) -> None:
        if self.type_var.get().upper() == "LIMIT":
            self.price_entry.configure(state="normal")
        else:
            self.price_var.set("")
            self.price_entry.configure(state="disabled")

    def _start_place_order(self) -> None:
        self.place_button.configure(state="disabled")
        self.status_var.set("Placing order...")
        thread = threading.Thread(target=self._place_order, daemon=True)
        thread.start()

    def _place_order(self) -> None:
        try:
            price = self.price_var.get().strip() or None
            payload = build_order_payload(
                symbol=self.symbol_var.get(),
                side=self.side_var.get(),
                order_type=self.type_var.get(),
                quantity=self.quantity_var.get(),
                price=price,
            )
            client = BinanceFuturesClient()
            response = client.place_order(payload)
            output = self._format_success(payload, response)
            self.root.after(0, lambda: self._show_success(output))
        except ValidationError as exc:
            logger.warning("Validation error: %s", exc)
            self.root.after(0, lambda: self._show_failure(f"FAILURE: Invalid input. {exc}"))
        except BinanceAPIError as exc:
            logger.error("Binance API error: %s", exc)
            details = f"\nDetails: {exc.payload}" if exc.payload else ""
            self.root.after(0, lambda: self._show_failure(f"FAILURE: Binance API error. {exc}{details}"))
        except BinanceClientError as exc:
            logger.error("Client error: %s", exc)
            self.root.after(0, lambda: self._show_failure(f"FAILURE: {exc}"))
        except Exception as exc:
            logger.exception("Unexpected UI application error")
            self.root.after(0, lambda: self._show_failure(f"FAILURE: Unexpected error. {exc}"))

    def _format_success(self, payload: dict[str, Any], response: dict[str, Any]) -> str:
        lines = [
            "Order Request Summary",
            "---------------------",
            f"Symbol: {payload['symbol']}",
            f"Side: {payload['side']}",
            f"Type: {payload['type']}",
            f"Quantity: {payload['quantity']}",
        ]

        if payload["type"] == "LIMIT":
            lines.extend(
                [
                    f"Price: {payload['price']}",
                    f"Time In Force: {payload['timeInForce']}",
                ]
            )

        lines.extend(
            [
                "",
                "Order Response",
                "--------------",
                f"Order ID: {response.get('orderId', 'N/A')}",
                f"Status: {response.get('status', 'N/A')}",
                f"Executed Qty: {response.get('executedQty', response.get('cumQty', 'N/A'))}",
                f"Avg Price: {response.get('avgPrice', 'N/A')}",
                f"Client Order ID: {response.get('clientOrderId', 'N/A')}",
                "",
                "SUCCESS: Order placed successfully.",
            ]
        )
        return "\n".join(lines)

    def _show_success(self, text: str) -> None:
        self._set_output(text)
        self.status_var.set("Success")
        self.place_button.configure(state="normal")
        messagebox.showinfo("Order placed", "Order placed successfully.")

    def _show_failure(self, text: str) -> None:
        self._set_output(text)
        self.status_var.set("Failed")
        self.place_button.configure(state="normal")
        messagebox.showerror("Order failed", text.splitlines()[0])

    def _set_output(self, text: str) -> None:
        self.output.configure(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)
        self.output.configure(state="disabled")

    def _clear_output(self) -> None:
        self._set_output("")
        self.status_var.set("Ready")


def main() -> None:
    setup_logging()
    root = tk.Tk()
    TradingBotUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

