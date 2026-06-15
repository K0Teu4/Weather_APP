"""
График почасовой температуры.
С подписями температуры на точки.
"""

import pyqtgraph as pg
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont

from src.models.weather import HourlyForecast


class HourlyChart(QWidget):
    """График температуры на 24 часа."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)
        self.setMaximumHeight(220)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.plot = pg.PlotWidget()
        self.plot.setBackground(None)
        self.plot.showGrid(x=True, y=True, alpha=0.1)
        self.plot.setMenuEnabled(False)
        self.plot.setMouseEnabled(x=False, y=False)
        
        # Стили осей
        self.plot.getAxis('bottom').setPen(QColor(255, 255, 255, 100))
        self.plot.getAxis('left').setPen(QColor(255, 255, 255, 100))
        self.plot.getAxis('bottom').setTextPen(QColor(255, 255, 255, 150))
        self.plot.getAxis('left').setTextPen(QColor(255, 255, 255, 150))
        
        layout.addWidget(self.plot)
    
    def update_data(self, hourly: list[HourlyForecast]):
        """Обновляет график с подписями."""
        self.plot.clear()
        
        if not hourly:
            return
        
        x = list(range(len(hourly)))
        y = [h.temperature for h in hourly]
        times = [h.time for h in hourly]
        
        # Линия
        pen = pg.mkPen(color=QColor(79, 195, 247), width=2)
        self.plot.plot(x, y, pen=pen, symbol='o', symbolSize=6,
                      symbolBrush=QColor(255, 215, 0), symbolPen=pg.mkPen(width=0))
        
        # Подписи температуры над точками (каждые 3 часа)
        for i in range(0, len(hourly), 3):
            text = pg.TextItem(f"{y[i]:.0f}°", anchor=(0.5, 1.5))
            text.setFont(QFont("Segoe UI", 8))
            text.setColor(QColor(255, 255, 255, 200))
            self.plot.addItem(text)
            text.setPos(x[i], y[i])
        
        # Подписи времени
        ticks = [(i, times[i]) for i in range(0, len(times), 3)]
        self.plot.getAxis('bottom').setTicks([ticks])
        
        self.plot.setXRange(-0.5, len(hourly) - 0.5)
        self.plot.setYRange(min(y) - 3, max(y) + 3)