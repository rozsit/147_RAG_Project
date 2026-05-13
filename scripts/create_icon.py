# tests/create_icon.py
from PySide6.QtGui import QPixmap, QColor, QPainter, QFont
from PySide6.QtWidgets import QApplication
import sys

app = QApplication(sys.argv)

# 64x64 pixel icon
pixmap = QPixmap(64, 64)
pixmap.fill(QColor("#1e1e1e"))

painter = QPainter(pixmap)
painter.setFont(QFont("Arial", 32))
painter.setPen(QColor("#2a82da"))
painter.drawText(pixmap.rect(), 0x0084, "R")  # "R" character
painter.end()

pixmap.save("assets/icon.png")
print("Ikon létrehozva: assets/icon.png")