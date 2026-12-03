import sys
import random
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QGraphicsOpacityEffect,
)
from PyQt5.QtCore import (
    QPropertyAnimation,
    QTimer,
    Qt,
    QPointF,
)
from PyQt5.QtGui import (
    QPixmap,
    QPainter,
    QColor,
    QBrush,
)


class Particle:
    def __init__(self, x, y):
        self.pos = QPointF(x, y)
        self.vel = QPointF(
            random.uniform(-1, 1), random.uniform(-1, 1)
        )
        self.life = random.randint(200, 500)
        self.max_life = self.life
        self.size = random.uniform(5, 12)
        colors = [
            "red", "blue", "green", "yellow", "purple", "orange"
        ]
        self.color = QColor(random.choice(colors))

    def update(self):
        self.pos += self.vel
        self.life -= 1

    def is_dead(self):
        return self.life <= 0

    def alpha(self):
        return int(255 * (self.life / self.max_life))


class ParticleBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.particles = []
        self.setStyleSheet("background-color: #f0f8ff;")
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.update_particles)
        self._timer.start(30)

    def initialize_particles(self):
        self.particles = []
        for _ in range(50):
            self.add_particle()

    def add_particle(self):
        x = random.randint(0, self.width())
        y = random.randint(0, self.height())
        self.particles.append(Particle(x, y))

    def update_particles(self):
        width = self.width()
        height = self.height()
        for p in self.particles[:]:
            p.update()
            p.pos.setX(max(0.0, min(float(width), p.pos.x())))
            p.pos.setY(max(0.0, min(float(height), p.pos.y())))
            if p.is_dead():
                self.particles.remove(p)
                self.add_particle()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)

        for p in self.particles:
            brush_color = QColor(p.color)
            brush_color.setAlpha(p.alpha())
            painter.setBrush(QBrush(brush_color))
            painter.drawEllipse(p.pos, p.size, p.size)
            pen_color = QColor(0, 0, 0, p.alpha())
            painter.setPen(pen_color)
            painter.setBrush(Qt.NoBrush)
            start_point = p.pos + QPointF(0, p.size)
            end_point = p.pos + QPointF(0, p.size + 10)
            painter.drawLine(start_point, end_point)


class Otkrytka(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Открытка")
        self._original_pixmap = None

        self.bg = ParticleBackground(self)
        self.bg.lower()

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        pixmap = QPixmap("1.png")
        if pixmap.isNull():
            self.image_label.setText(
                "🖼️\nИзображение\n(файл не найден)"
            )
            self.image_label.setStyleSheet(
                """
                background-color: #e0f7fa;
                color: #006064;
                border: 1px solid #80deea;
                border-radius: 10px;
                font: 14px Arial;
            """
            )
        else:
            self._original_pixmap = pixmap
            scaled_pixmap = pixmap.scaled(
                400, 250, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
            self.image_label.setStyleSheet(
                "background-color: rgba(255, 255, 255, 0.9); "
                "border-radius: 10px;"
            )

        self.text_label = QLabel(
            "Желаю вам \n здоровья и счастья!"
        )
        self.text_label.setAlignment(Qt.AlignCenter)
        self.text_label.setWordWrap(True)
        self.text_label.setStyleSheet(
            """
            font: bold 16px Arial;
            color: #d81b60;
            margin-top: 10px;
            background-color: rgba(255, 255, 255, 0.9);
            border-radius: 10px;
        """
        )

        self.effect_image = QGraphicsOpacityEffect(self.image_label)
        self.image_label.setGraphicsEffect(self.effect_image)

        self.effect_text = QGraphicsOpacityEffect(self.text_label)
        self.text_label.setGraphicsEffect(self.effect_text)

        self.anim_image = QPropertyAnimation(self.effect_image, b"opacity")
        self.anim_image.setDuration(1000)
        self.anim_image.setStartValue(0)
        self.anim_image.setEndValue(1)

        self.anim_text = QPropertyAnimation(self.effect_text, b"opacity")
        self.anim_text.setDuration(1000)
        self.anim_text.setStartValue(0)
        self.anim_text.setEndValue(1)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.image_label)
        layout.addWidget(self.text_label)

        container = QWidget()
        container.setLayout(layout)
        container.setStyleSheet("background-color: transparent;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addStretch(1)
        main_layout.addWidget(container, 0, Qt.AlignHCenter)
        main_layout.addStretch(1)

        self.setStyleSheet("background-color: #f0f8ff;")

        self.resize(500, 400)
        self.bg.setGeometry(0, 0, 500, 400)
        self.bg.initialize_particles()
        self._update_labels_size()

    def _update_labels_size(self):
        width = self.width()
        height = self.height()
        new_width = min(400, width - 40)
        new_image_height = min(250, int(height * 0.5))
        new_text_height = min(80, int(height * 0.15))

        if self._original_pixmap:
            scaled_pixmap = self._original_pixmap.scaled(
                new_width,
                new_image_height,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            )
            self.image_label.setPixmap(scaled_pixmap)
        else:
            self.image_label.adjustSize()

        self.image_label.setFixedSize(new_width, new_image_height)
        self.text_label.setFixedSize(new_width, new_text_height)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.bg.setGeometry(0, 0, self.width(), self.height())
        self._update_labels_size()

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(50, self.anim_image.start)
        QTimer.singleShot(550, self.anim_text.start)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps)
    app.setAttribute(Qt.AA_EnableHighDpiScaling)
    window = Otkrytka()
    window.show()
    sys.exit(app.exec_())
