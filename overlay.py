"""
Overlay Tkinter — janela always-on-top, semi-transparente,
que exibe as legendas traduzidas em tempo real.
"""

import tkinter as tk
import queue
import threading
import config


class Overlay:
    def __init__(self, text_queue: queue.Queue):
        self.text_queue = text_queue
        self.history = []
        self._running = True

    def run(self):
        """Inicia a janela — deve ser chamado na thread principal."""
        self.root = tk.Tk()
        self.root.title("Tradutor em Tempo Real")
        self.root.attributes("-topmost", True)          # sempre na frente
        self.root.attributes("-alpha", config.OVERLAY_OPACITY)
        self.root.configure(bg="black")
        self.root.resizable(True, True)

        # Frame de status
        status_frame = tk.Frame(self.root, bg="#1a1a2e")
        status_frame.pack(fill=tk.X, padx=4, pady=(4, 0))

        self.status_label = tk.Label(
            status_frame,
            text="● Aguardando fala...",
            font=("Helvetica", 10),
            fg="#00ff88",
            bg="#1a1a2e",
            anchor="w",
        )
        self.status_label.pack(side=tk.LEFT, padx=6, pady=2)

        tk.Button(
            status_frame,
            text="✕",
            command=self._stop,
            font=("Helvetica", 10, "bold"),
            fg="white",
            bg="#cc2200",
            relief=tk.FLAT,
            padx=6,
        ).pack(side=tk.RIGHT, padx=4)

        # Área de texto
        self.text_widget = tk.Text(
            self.root,
            font=("Helvetica", config.OVERLAY_FONT_SIZE),
            fg="white",
            bg="black",
            wrap=tk.WORD,
            state=tk.DISABLED,
            height=6,
            width=70,
            relief=tk.FLAT,
            padx=8,
            pady=6,
        )
        self.text_widget.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # Tags de cor para original vs tradução
        self.text_widget.tag_config("original", foreground="#888888", font=("Helvetica", 10))
        self.text_widget.tag_config("translated", foreground="white", font=("Helvetica", config.OVERLAY_FONT_SIZE, "bold"))
        self.text_widget.tag_config("processing", foreground="#ffcc00", font=("Helvetica", 10, "italic"))

        self._poll()
        self.root.protocol("WM_DELETE_WINDOW", self._stop)
        self.root.mainloop()

    def _poll(self):
        """Verifica a fila de mensagens a cada 100ms."""
        try:
            while True:
                msg = self.text_queue.get_nowait()
                self._handle_message(msg)
        except queue.Empty:
            pass

        if self._running:
            self.root.after(100, self._poll)

    def _handle_message(self, msg: dict):
        msg_type = msg.get("type")

        if msg_type == "processing":
            self.status_label.config(text="⚙  Processando...", fg="#ffcc00")

        elif msg_type == "result":
            original = msg.get("original", "")
            translated = msg.get("translated", "")
            self.status_label.config(text="● Aguardando fala...", fg="#00ff88")
            self._append(original, translated)

        elif msg_type == "error":
            self.status_label.config(text=f"⚠ Erro: {msg.get('message', '')}", fg="#ff4444")

    def _append(self, original: str, translated: str):
        self.history.append((original, translated))
        if len(self.history) > config.MAX_HISTORY_LINES:
            self.history.pop(0)

        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete("1.0", tk.END)

        for orig, trans in self.history:
            self.text_widget.insert(tk.END, f"{orig}\n", "original")
            self.text_widget.insert(tk.END, f"{trans}\n\n", "translated")

        self.text_widget.see(tk.END)
        self.text_widget.config(state=tk.DISABLED)

    def _stop(self):
        self._running = False
        self.root.destroy()
