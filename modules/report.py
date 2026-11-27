"""Tiny logger: prints to the console AND keeps the text so it can be saved
as an output trace (evidence for the report)."""
import os


class Logger:
    def __init__(self):
        self.lines = []

    def log(self, text=""):
        print(text)
        self.lines.append(str(text))

    __call__ = log          # lets us write  log("text")  as well as  log.log("text")

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.lines) + "\n")
