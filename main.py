"""
SWC - Save With Cards  (نسخة PySide6 الكاملة + نطق ElevenLabs حسب الوجه الظاهر)

المتطلبات:
    pip install PySide6 requests
"""
import csv
import datetime as dt
import json
import math
import os
import random
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request

from PySide6.QtCore import (
    QEasingCurve,
    QPointF,
    QRectF,
    Qt,
    QTimer,
    QUrl,
    QVariantAnimation,
)
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QShortcut,
    QTransform,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

try:
    from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
    HAS_MEDIA = True
except Exception:
    QAudioOutput = None
    QMediaPlayer = None
    HAS_MEDIA = False

DATA_FILE = "swc_cards.json"
SETTINGS_FILE = "swc_settings.json"
BACKUP_DIR = "swc_backups"
DEFAULT_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Rachel افتراضي في ElevenLabs

BG_HEX = "#1e1e2e"
CELL_W, CELL_H = 360, 290
CW, CH = 300, 200
THICK = 12
CAM = 800.0
FLIP_DURATION_MS = 650

THEMES = {
    "front": {
        "top": QColor("#6366f1"),
        "bottom": QColor("#2563eb"),
        "edge": QColor(30, 41, 120),
        "label": "FRONT",
    },
    "back": {
        "top": QColor("#34d399"),
        "bottom": QColor("#047857"),
        "edge": QColor(6, 78, 59),
        "label": "BACK",
    },
}

I18N = {
    "ar": {
        "app_title": "SWC - Save With Cards",
        "cards_count": "{n} بطاقة",
        "due_count": "({d} مستحقة للمراجعة)",
        "add": "＋  إضافة",
        "edit": "✎  تعديل",
        "remove": "✕  حذف",
        "study": "▶  مذاكرة",
        "quiz": "?  اختبار",
        "cancel": "إلغاء",
        "all_decks": "كل المجموعات",
        "search_ph": "ابحث في الكلمة، المثال، أو المعنى...",
        "only_examples": "أمثلة فقط",
        "only_due": "المستحقة فقط",
        "swap_sides": "عكس الوجهين",
        "shuffle": "خلط",
        "speak": "🔊 نطق",
        "set_key": "🔑 مفتاح ElevenLabs",
        "export_json": "تصدير JSON",
        "import_json": "استيراد JSON",
        "export_csv": "تصدير CSV",
        "import_csv": "استيراد CSV",
        "lang_btn": "EN",
        "pick_edit": "اختر البطاقة التي تريد تعديلها",
        "pick_remove": "اختر البطاقة التي تريد حذفها",
        "no_cards": "لا توجد بطاقات بعد.",
        "confirm_del": "هل تريد حذف هذه البطاقة؟",
        "warn_fields": "الرجاء كتابة الكلمة (Front) والمعنى (Back) على الأقل.",
        "save": "حفظ",
        "front_lbl": "الوجه الأمامي (Front)",
        "ex_lbl": "أمثلة (اختياري)",
        "back_lbl": "الوجه الخلفي (Back)",
        "deck_lbl": "المجموعة (Deck)",
        "add_title": "إضافة بطاقة جديدة",
        "edit_title": "تعديل البطاقة",
        "show_back": "إظهار الوجه الخلفي",
        "hard": "صعب (غداً)",
        "good": "جيد (3 أيام)",
        "easy": "سهل (7 أيام)",
        "exit_study": "إنهاء المذاكرة",
        "study_done": "أحسنت! أنهيت جميع البطاقات في جلسة المذاكرة.",
        "quiz_title": "اختبار سريع",
        "quiz_prompt": "ما معنى / مقابل البطاقة التالية؟",
        "quiz_answer_ph": "اكتب إجابتك هنا...",
        "check_ans": "تحقق",
        "next_q": "التالي",
        "correct": "إجابة صحيحة!",
        "wrong": "الإجابة الصحيحة هي: {ans}",
        "api_prompt_title": "ElevenLabs API Key",
        "api_prompt_label": "أدخل مفتاح ElevenLabs API للنطق الصوتي:",
        "api_missing": "لم يتم إدخال مفتاح ElevenLabs API.",
        "tts_error": "تعذر توليد الصوت من ElevenLabs:\n{err}",
        "media_missing": "مكتبة تشغيل الصوت (QtMultimedia) غير متوفرة.",
        "nothing_to_speak": "لا يوجد نص لنطقه على الوجه الظاهر.",
        "exported": "تم التصدير بنجاح إلى:\n{path}",
        "imported": "تم استيراد {n} بطاقة بنجاح.",
    },
    "en": {
        "app_title": "SWC - Save With Cards",
        "cards_count": "{n} cards",
        "due_count": "({d} due)",
        "add": "＋  Add",
        "edit": "✎  Edit",
        "remove": "✕  Remove",
        "study": "▶  Study",
        "quiz": "?  Quiz",
        "cancel": "Cancel",
        "all_decks": "All Decks",
        "search_ph": "Search front, example, or back...",
        "only_examples": "With Examples",
        "only_due": "Due Only",
        "swap_sides": "Swap Sides",
        "shuffle": "Shuffle",
        "speak": "🔊 Speak",
        "set_key": "🔑 ElevenLabs Key",
        "export_json": "Export JSON",
        "import_json": "Import JSON",
        "export_csv": "Export CSV",
        "import_csv": "Import CSV",
        "lang_btn": "عربي",
        "pick_edit": "Click a card to edit it",
        "pick_remove": "Click a card to remove it",
        "no_cards": "No cards available.",
        "confirm_del": "Do you want to delete this card?",
        "warn_fields": "Please enter at least Front and Back.",
        "save": "Save",
        "front_lbl": "Front",
        "ex_lbl": "Examples (optional)",
        "back_lbl": "Back",
        "deck_lbl": "Deck",
        "add_title": "Add Card",
        "edit_title": "Edit Card",
        "show_back": "Show Back",
        "hard": "Hard (1d)",
        "good": "Good (3d)",
        "easy": "Easy (7d)",
        "exit_study": "Exit Study",
        "study_done": "Great job! You finished all cards in this study session.",
        "quiz_title": "Quick Quiz",
        "quiz_prompt": "What is the matching side for this card?",
        "quiz_answer_ph": "Type your answer...",
        "check_ans": "Check",
        "next_q": "Next",
        "correct": "Correct!",
        "wrong": "Expected answer: {ans}",
        "api_prompt_title": "ElevenLabs API Key",
        "api_prompt_label": "Enter your ElevenLabs API key for speech:",
        "api_missing": "ElevenLabs API key was not provided.",
        "tts_error": "Failed to generate speech via ElevenLabs:\n{err}",
        "media_missing": "Audio playback module (QtMultimedia) is unavailable.",
        "nothing_to_speak": "No text on the visible side to speak.",
        "exported": "Exported successfully to:\n{path}",
        "imported": "Imported {n} cards successfully.",
    },
}

RTL_RE = re.compile(r"[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]")


def is_rtl(text: str) -> bool:
    for ch in text:
        if ch.isalpha():
            return bool(RTL_RE.match(ch))
    return False


def now_ts() -> float:
    return time.time()


def is_card_due(card: dict) -> bool:
    due_at = float(card.get("due_at", 0.0) or 0.0)
    return due_at <= now_ts()


def apply_widget_direction(widget, text: str):
    rtl = is_rtl(text)
    widget.setLayoutDirection(Qt.RightToLeft if rtl else Qt.LeftToRight)
    if isinstance(widget, QLineEdit):
        widget.setAlignment(Qt.AlignRight | Qt.AlignVCenter if rtl else Qt.AlignLeft | Qt.AlignVCenter)
    elif isinstance(widget, QTextEdit):
        widget.setAlignment(Qt.AlignRight if rtl else Qt.AlignLeft)


def project_point(pt, yaw_deg, pitch_deg, scale, cx, cy):
    x, y, z = pt
    ya = math.radians(yaw_deg)
    pa = math.radians(pitch_deg)

    x1 = x * math.cos(ya) + z * math.sin(ya)
    z1 = -x * math.sin(ya) + z * math.cos(ya)

    y1 = y * math.cos(pa) - z1 * math.sin(pa)
    z2 = y * math.sin(pa) + z1 * math.cos(pa)

    f = CAM / max(120.0, CAM + z2)
    return QPointF(cx + x1 * f * scale, cy + y1 * f * scale)


def quad_to_transform(src_rect: QRectF, dst_quad: list[QPointF]) -> QTransform | None:
    t = QTransform()
    ok = QTransform.quadToQuad(
        [
            src_rect.topLeft(),
            src_rect.topRight(),
            src_rect.bottomRight(),
            src_rect.bottomLeft(),
        ],
        dst_quad,
        t,
    )
    return t if ok else None


class CardFaceRenderer:
    """يرسم وجه البطاقة إلى QPixmap مع التخزين المؤقت ودعم كل اللغات."""

    _pixmap_cache: dict[tuple, QPixmap] = {}

    @classmethod
    def get_face_pixmap(cls, side: str, main_text: str, example_text: str = "") -> QPixmap:
        key = (side, main_text, example_text)
        cached = cls._pixmap_cache.get(key)
        if cached is not None:
            return cached

        pm = QPixmap(CW, CH)
        pm.fill(Qt.transparent)
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        cls._paint_face(painter, side, main_text, example_text, QRectF(0.0, 0.0, float(CW), float(CH)))
        painter.end()

        if len(cls._pixmap_cache) > 512:
            cls._pixmap_cache.clear()
        cls._pixmap_cache[key] = pm
        return pm

    @staticmethod
    def _draw_fitted_text(
        painter: QPainter,
        text: str,
        rect: QRectF,
        size_max: int,
        size_min: int,
        bold: bool,
        color: QColor,
    ):
        if not text.strip():
            return
        rtl = is_rtl(text)
        align = (Qt.AlignRight if rtl else Qt.AlignLeft) | Qt.AlignVCenter
        if "\n" not in text and len(text.strip()) <= 24:
            align = Qt.AlignHCenter | Qt.AlignVCenter

        size = size_max
        while size >= size_min:
            font = QFont()
            font.setPointSize(size)
            font.setBold(bold)
            font.setStyleStrategy(QFont.PreferAntialias)
            fm = QFontMetrics(font)
            needed = fm.boundingRect(rect.toRect(), int(align) | int(Qt.TextWordWrap), text)
            if needed.width() <= rect.width() and needed.height() <= rect.height():
                painter.save()
                painter.setFont(font)
                painter.setPen(color)
                painter.setLayoutDirection(Qt.RightToLeft if rtl else Qt.LeftToRight)
                painter.drawText(rect, int(align) | int(Qt.TextWordWrap), text)
                painter.restore()
                return
            size -= 2

        font = QFont()
        font.setPointSize(size_min)
        font.setBold(bold)
        painter.save()
        painter.setFont(font)
        painter.setPen(color)
        painter.drawText(rect, int(align) | int(Qt.TextWordWrap), text)
        painter.restore()

    @classmethod
    def _paint_face(
        cls,
        painter: QPainter,
        side: str,
        main_text: str,
        example_text: str,
        rect: QRectF,
    ):
        th = THEMES[side]
        radius = 28.0

        path = QPainterPath()
        path.addRoundedRect(rect, radius, radius)

        painter.save()
        painter.setClipPath(path)

        grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        grad.setColorAt(0.0, th["top"])
        grad.setColorAt(1.0, th["bottom"])
        painter.fillRect(rect, grad)

        gloss_rect = QRectF(
            rect.left() - rect.width() * 0.35,
            rect.top() - rect.height() * 1.25,
            rect.width() * 1.7,
            rect.height() * 1.65,
        )
        painter.setBrush(QColor(255, 255, 255, 28))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(gloss_rect)

        inner_rect = rect.adjusted(4, 4, -4, -4)
        inner_path = QPainterPath()
        inner_path.addRoundedRect(inner_rect, radius - 4, radius - 4)
        painter.setPen(QPen(QColor(255, 255, 255, 85), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(inner_path)

        pad = 24.0
        content_w = rect.width() - 2 * pad

        if side == "front":
            if example_text.strip():
                top_box = QRectF(rect.left() + pad, rect.top() + 20, content_w, 92)
                cls._draw_fitted_text(
                    painter, main_text, top_box, 26, 13, True, QColor(255, 255, 255, 255)
                )
                sep_y = rect.top() + 120
                painter.setPen(QPen(QColor(255, 255, 255, 95), 1.5))
                painter.drawLine(
                    QPointF(rect.left() + pad + 16, sep_y),
                    QPointF(rect.right() - pad - 16, sep_y),
                )

                ex_box = QRectF(rect.left() + pad, rect.top() + 128, content_w, 44)
                cls._draw_fitted_text(
                    painter, example_text, ex_box, 14, 10, False, QColor(224, 231, 255, 235)
                )
            else:
                mid_box = QRectF(rect.left() + pad, rect.top() + 24, content_w, 136)
                cls._draw_fitted_text(
                    painter, main_text, mid_box, 30, 14, True, QColor(255, 255, 255, 255)
                )
        else:
            back_box = QRectF(rect.left() + pad, rect.top() + 22, content_w, 142)
            cls._draw_fitted_text(
                painter, main_text, back_box, 25, 13, True, QColor(255, 255, 255, 255)
            )

        footer_font = QFont()
        footer_font.setPointSize(9)
        footer_font.setBold(True)
        painter.setFont(footer_font)
        painter.setPen(QColor(255, 255, 255, 150))
        painter.drawText(
            QRectF(rect.left(), rect.bottom() - 26, rect.width(), 20),
            Qt.AlignHCenter | Qt.AlignVCenter,
            th["label"],
        )

        painter.restore()


class FlashcardWidget(QWidget):
    """بطاقة ثلاثية الأبعاد قابلة للإمالة بالماوس والقلب بالضغط."""

    def __init__(
        self,
        card_data: dict,
        on_click_cb,
        on_focus_cb=None,
        swapped: bool = False,
        hide_back: bool = False,
        parent=None,
    ):
        super().__init__(parent)
        self.card_data = card_data
        self.on_click_cb = on_click_cb
        self.on_focus_cb = on_focus_cb
        self.swapped = swapped
        self.hide_back = hide_back

        self.theta = 0.0
        self.yaw = 0.0
        self.pitch = 0.0
        self.t_yaw = 0.0
        self.t_pitch = 0.0
        self.lift = 0.0
        self.flipping = False

        self.setFixedSize(CELL_W, CELL_H)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)

        self._flip_anim = QVariantAnimation(self)
        self._flip_anim.setDuration(FLIP_DURATION_MS)
        self._flip_anim.setEasingCurve(QEasingCurve.InOutCubic)
        self._flip_anim.valueChanged.connect(self._on_flip_step)
        self._flip_anim.finished.connect(self._on_flip_done)
        self._start_theta = 0.0

        self._smooth_timer = QTimer(self)
        self._smooth_timer.setInterval(16)
        self._smooth_timer.timeout.connect(self._tick_tilt)

    def _current_visible_side(self) -> str:
        t = (self.theta + 180.0) % 360.0 - 180.0
        return "front" if abs(t) <= 90.0 else "back"

    def active_spoken_text(self) -> str:
        """ينطق نص Front فقط إذا لم تكن مقلوبة، أو نص Back فقط إذا كانت مقلوبة."""
        f_txt, _ex_txt, b_txt = self._effective_faces()
        if self._current_visible_side() == "front":
            return f_txt.strip()
        return "" if self.hide_back else b_txt.strip()

    def _effective_faces(self) -> tuple[str, str, str]:
        f = self.card_data.get("front", "")
        ex = self.card_data.get("example", "")
        b = self.card_data.get("back", "")
        if self.swapped:
            return b, "", f
        return f, ex, b

    def set_options(self, swapped: bool | None = None, hide_back: bool | None = None):
        if swapped is not None:
            self.swapped = swapped
        if hide_back is not None:
            self.hide_back = hide_back
        self.update()

    def reset_to_front(self):
        self._flip_anim.stop()
        self.flipping = False
        self.theta = 0.0
        self.lift = 0.0
        self.update()

    def start_flip(self):
        if self.flipping:
            return
        self.flipping = True
        self._start_theta = self.theta
        self._flip_anim.stop()
        self._flip_anim.setStartValue(0.0)
        self._flip_anim.setEndValue(1.0)
        self._flip_anim.start()

    def _on_flip_step(self, val):
        p = float(val)
        self.theta = self._start_theta + 180.0 * p
        self.lift = math.sin(math.pi * p)
        self.update()

    def _on_flip_done(self):
        self.flipping = False
        self.theta %= 360.0
        self.lift = 0.0
        self.update()

    def _tick_tilt(self):
        busy = False
        for attr, target in (("yaw", self.t_yaw), ("pitch", self.t_pitch)):
            cur = getattr(self, attr)
            nxt = cur + (target - cur) * 0.24
            if abs(target - nxt) < 0.05:
                nxt = target
            else:
                busy = True
            setattr(self, attr, nxt)
        self.update()
        if not busy:
            self._smooth_timer.stop()

    def mouseMoveEvent(self, event):
        pos = event.position()
        nx = max(-1.0, min(1.0, (pos.x() - CELL_W / 2.0) / (CELL_W / 2.0)))
        ny = max(-1.0, min(1.0, (pos.y() - CELL_H / 2.0) / (CELL_H / 2.0)))
        self.t_yaw = -nx * 14.0
        self.t_pitch = ny * 10.0
        if not self._smooth_timer.isActive():
            self._smooth_timer.start()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        self.t_yaw = 0.0
        self.t_pitch = 0.0
        if not self._smooth_timer.isActive():
            self._smooth_timer.start()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self.on_focus_cb is not None:
                self.on_focus_cb(self)
            if self.on_click_cb(self):
                event.accept()
                return
            self.start_flip()
            event.accept()
            return
        super().mousePressEvent(event)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)

        painter.fillRect(self.rect(), QColor(BG_HEX))

        total_yaw = self.theta + self.yaw
        t = (total_yaw + 180.0) % 360.0 - 180.0
        if abs(t) <= 90.0:
            side, phi = "front", t
        else:
            side, phi = "back", (t - 180.0 if t > 0.0 else t + 180.0)

        scale = 1.0 + 0.07 * self.lift
        cx = CELL_W / 2.0
        cy = CELL_H / 2.0 - 8.0 * self.lift
        hw, hh, hz = CW / 2.0, CH / 2.0, THICK / 2.0

        spread = CW * 0.48 * scale * (0.35 + 0.65 * abs(math.cos(math.radians(phi))))
        sy = CELL_H / 2.0 + CH / 2.0 + 22.0 + 6.0 * self.lift
        shadow_alpha = max(30, int(110 - 35 * self.lift))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, shadow_alpha))
        painter.drawEllipse(QRectF(cx - spread, sy - 8.0, spread * 2.0, 16.0))

        base_pts = [(-hw, -hh, -hz), (hw, -hh, -hz), (hw, hh, -hz), (-hw, hh, -hz)]
        edge_col = THEMES[side]["edge"]
        for n in range(5):
            z = hz - (THICK * n / 5.0)
            quad = [project_point((x, y, z), phi, self.pitch, scale, cx, cy) for x, y, _ in base_pts]
            poly_path = QPainterPath()
            poly_path.moveTo(quad[0])
            for pt in quad[1:]:
                poly_path.lineTo(pt)
            poly_path.closeSubpath()
            mix = 0.85 + 0.45 * (n / 5.0)
            c = QColor(
                min(255, int(edge_col.red() * mix + 25)),
                min(255, int(edge_col.green() * mix + 25)),
                min(255, int(edge_col.blue() * mix + 25)),
            )
            painter.fillPath(poly_path, c)

        dst_quad = [project_point(p, phi, self.pitch, scale, cx, cy) for p in base_pts]
        src_rect = QRectF(0.0, 0.0, float(CW), float(CH))
        transform = quad_to_transform(src_rect, dst_quad)
        if transform is not None:
            f_txt, ex_txt, b_txt = self._effective_faces()
            if side == "front":
                face_pm = CardFaceRenderer.get_face_pixmap("front", f_txt, ex_txt)
            else:
                hidden_txt = "•••" if self.hide_back else b_txt
                face_pm = CardFaceRenderer.get_face_pixmap("back", hidden_txt, "")

            painter.save()
            painter.setTransform(transform, combine=True)
            painter.drawPixmap(0, 0, face_pm)

            shade_factor = max(-1.0, min(1.0, phi / 75.0))
            if shade_factor > 0:
                painter.fillRect(src_rect, QColor(0, 0, 0, int(65 * shade_factor)))
            elif shade_factor < 0:
                painter.fillRect(src_rect, QColor(255, 255, 255, int(35 * abs(shade_factor))))
            painter.restore()


class CardDialog(QDialog):
    """نافذة لإضافة أو تعديل بطاقة."""

    def __init__(self, strings: dict, is_edit: bool, on_save, initial: dict | None = None, parent=None):
        super().__init__(parent)
        self.strings = strings
        self.setWindowTitle(strings["edit_title"] if is_edit else strings["add_title"])
        self.setStyleSheet(f"background-color: {BG_HEX}; color: #cdd6f4;")
        self.resize(620, 440)
        self.on_save = on_save

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(8)

        heading = QLabel(strings["edit_title"] if is_edit else strings["add_title"])
        heading.setStyleSheet("font-size: 17px; font-weight: bold; color: #89b4fa;")
        layout.addWidget(heading)

        lbl_deck = QLabel(strings["deck_lbl"])
        lbl_deck.setStyleSheet("font-size: 12px; color: #a6adc8;")
        layout.addWidget(lbl_deck)

        self.deck_edit = QLineEdit()
        self.deck_edit.setStyleSheet(
            "background: #313244; color: #f9e2af; border: none; border-radius: 6px; padding: 6px 8px; font-size: 13px;"
        )
        layout.addWidget(self.deck_edit)

        lbl_front = QLabel(strings["front_lbl"])
        lbl_front.setStyleSheet("font-size: 13px; font-weight: bold;")
        layout.addWidget(lbl_front)

        self.front_edit = QLineEdit()
        self.front_edit.setStyleSheet(
            "background: #313244; color: white; border: none; border-radius: 6px; padding: 8px; font-size: 15px;"
        )
        layout.addWidget(self.front_edit)

        lbl_ex = QLabel(strings["ex_lbl"])
        lbl_ex.setStyleSheet("font-size: 12px; color: #a6adc8;")
        layout.addWidget(lbl_ex)

        self.example_edit = QTextEdit()
        self.example_edit.setFixedHeight(68)
        self.example_edit.setStyleSheet(
            "background: #313244; color: #bac2de; border: none; border-radius: 6px; padding: 6px; font-size: 13px;"
        )
        layout.addWidget(self.example_edit)

        lbl_back = QLabel(strings["back_lbl"])
        lbl_back.setStyleSheet("font-size: 13px; font-weight: bold;")
        layout.addWidget(lbl_back)

        self.back_edit = QTextEdit()
        self.back_edit.setStyleSheet(
            "background: #313244; color: white; border: none; border-radius: 6px; padding: 8px; font-size: 14px;"
        )
        layout.addWidget(self.back_edit)

        if initial:
            self.deck_edit.setText(initial.get("deck", "General"))
            self.front_edit.setText(initial.get("front", ""))
            self.example_edit.setPlainText(initial.get("example", ""))
            self.back_edit.setPlainText(initial.get("back", ""))
        else:
            self.deck_edit.setText("General")

        for w, getter in (
            (self.deck_edit, self.deck_edit.text),
            (self.front_edit, self.front_edit.text),
            (self.example_edit, self.example_edit.toPlainText),
            (self.back_edit, self.back_edit.toPlainText),
        ):
            w.textChanged.connect(lambda _=None, widget=w, fn=getter: apply_widget_direction(widget, fn()))
            apply_widget_direction(w, getter())

        btn_row = QHBoxLayout()
        save_btn = QPushButton(strings["save"])
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet(
            "background: #3b82f6; color: white; font-weight: bold; font-size: 13px; padding: 9px 18px; border-radius: 6px;"
        )
        save_btn.clicked.connect(self._accept_form)

        cancel_btn = QPushButton(strings["cancel"])
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setStyleSheet(
            "background: #45475a; color: #cdd6f4; font-size: 13px; padding: 9px 18px; border-radius: 6px;"
        )
        cancel_btn.clicked.connect(self.reject)

        btn_row.addWidget(save_btn, stretch=1)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        self.front_edit.setFocus()

    def _accept_form(self):
        deck = self.deck_edit.text().strip() or "General"
        front = self.front_edit.text().strip()
        example = self.example_edit.toPlainText().strip()
        back = self.back_edit.toPlainText().strip()
        if not front or not back:
            QMessageBox.warning(self, "تنبيه", self.strings["warn_fields"])
            return
        self.on_save(deck, front, example, back)
        self.accept()


class StudyDialog(QDialog):
    """وضع المذاكرة مع إخفاء الوجه الخلفي وجدولة التكرار المتباعد."""

    def __init__(self, strings: dict, cards: list[dict], swapped: bool, on_rate, on_speak, parent=None):
        super().__init__(parent)
        self.strings = strings
        self.queue = list(cards)
        self.swapped = swapped
        self.on_rate = on_rate
        self.on_speak = on_speak
        self.idx = 0

        self.setWindowTitle(strings["study"])
        self.setStyleSheet(f"background-color: {BG_HEX}; color: #cdd6f4;")
        self.resize(460, 480)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        self.progress_lbl = QLabel("")
        self.progress_lbl.setAlignment(Qt.AlignCenter)
        self.progress_lbl.setStyleSheet("font-size: 13px; color: #a6adc8;")
        layout.addWidget(self.progress_lbl)

        self.card_widget = FlashcardWidget(
            self.queue[0], on_click_cb=lambda _c: False, swapped=self.swapped, hide_back=True
        )
        layout.addWidget(self.card_widget, alignment=Qt.AlignHCenter)

        action_row = QHBoxLayout()
        self.reveal_btn = QPushButton(strings["show_back"])
        self.reveal_btn.setCursor(Qt.PointingHandCursor)
        self.reveal_btn.setStyleSheet(
            "background: #6366f1; color: white; font-weight: bold; padding: 8px 16px; border-radius: 6px;"
        )
        self.reveal_btn.clicked.connect(self._reveal)

        self.speak_btn = QPushButton(strings["speak"])
        self.speak_btn.setCursor(Qt.PointingHandCursor)
        self.speak_btn.setStyleSheet(
            "background: #10b981; color: white; font-weight: bold; padding: 8px 16px; border-radius: 6px;"
        )
        self.speak_btn.clicked.connect(lambda: self.on_speak(self.card_widget.active_spoken_text()))

        action_row.addWidget(self.reveal_btn)
        action_row.addWidget(self.speak_btn)
        layout.addLayout(action_row)

        rate_row = QHBoxLayout()
        self.hard_btn = QPushButton(strings["hard"])
        self.good_btn = QPushButton(strings["good"])
        self.easy_btn = QPushButton(strings["easy"])

        for btn, col in (
            (self.hard_btn, "#ef4444"),
            (self.good_btn, "#3b82f6"),
            (self.easy_btn, "#10b981"),
        ):
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(
                f"background: {col}; color: white; font-weight: bold; padding: 8px 12px; border-radius: 6px;"
            )
            rate_row.addWidget(btn)

        self.hard_btn.clicked.connect(lambda: self._rate_current(1))
        self.good_btn.clicked.connect(lambda: self._rate_current(3))
        self.easy_btn.clicked.connect(lambda: self._rate_current(7))
        layout.addLayout(rate_row)

        exit_btn = QPushButton(strings["exit_study"])
        exit_btn.setCursor(Qt.PointingHandCursor)
        exit_btn.setStyleSheet("background: #45475a; color: #cdd6f4; padding: 7px 14px; border-radius: 6px;")
        exit_btn.clicked.connect(self.accept)
        layout.addWidget(exit_btn, alignment=Qt.AlignHCenter)

        self._load_current()

    def _load_current(self):
        if self.idx >= len(self.queue):
            QMessageBox.information(self, self.strings["study"], self.strings["study_done"])
            self.accept()
            return
        c = self.queue[self.idx]
        self.progress_lbl.setText(f"{self.idx + 1} / {len(self.queue)}  ·  {c.get('deck', 'General')}")
        self.card_widget.card_data = c
        self.card_widget.set_options(swapped=self.swapped, hide_back=True)
        self.card_widget.reset_to_front()

    def _reveal(self):
        self.card_widget.set_options(hide_back=False)
        self.card_widget.start_flip()

    def _rate_current(self, days: int):
        c = self.queue[self.idx]
        c["due_at"] = now_ts() + days * 86400
        self.on_rate(c)
        self.idx += 1
        self._load_current()


class QuizDialog(QDialog):
    """اختبار سريع للتحقق من حفظ الكلمات والمعاني."""

    def __init__(self, strings: dict, cards: list[dict], swapped: bool, parent=None):
        super().__init__(parent)
        self.strings = strings
        self.questions = list(cards)
        random.shuffle(self.questions)
        self.swapped = swapped
        self.idx = 0
        self.score = 0

        self.setWindowTitle(strings["quiz_title"])
        self.setStyleSheet(f"background-color: {BG_HEX}; color: #cdd6f4;")
        self.resize(520, 300)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: #a6adc8; font-size: 12px;")
        layout.addWidget(self.status_lbl)

        self.prompt_lbl = QLabel(strings["quiz_prompt"])
        self.prompt_lbl.setStyleSheet("color: #89b4fa; font-size: 13px; font-weight: bold;")
        layout.addWidget(self.prompt_lbl)

        self.word_lbl = QLabel("")
        self.word_lbl.setWordWrap(True)
        self.word_lbl.setStyleSheet(
            "background: #313244; color: white; font-size: 20px; font-weight: bold; padding: 14px; border-radius: 8px;"
        )
        layout.addWidget(self.word_lbl)

        self.ans_edit = QLineEdit()
        self.ans_edit.setPlaceholderText(strings["quiz_answer_ph"])
        self.ans_edit.setStyleSheet(
            "background: #313244; color: white; font-size: 14px; padding: 8px; border-radius: 6px;"
        )
        self.ans_edit.returnPressed.connect(self._check)
        layout.addWidget(self.ans_edit)

        self.feedback_lbl = QLabel("")
        self.feedback_lbl.setWordWrap(True)
        self.feedback_lbl.setStyleSheet("font-size: 13px; font-weight: bold;")
        layout.addWidget(self.feedback_lbl)

        row = QHBoxLayout()
        self.check_btn = QPushButton(strings["check_ans"])
        self.check_btn.setCursor(Qt.PointingHandCursor)
        self.check_btn.setStyleSheet(
            "background: #3b82f6; color: white; font-weight: bold; padding: 8px 16px; border-radius: 6px;"
        )
        self.check_btn.clicked.connect(self._check)

        self.next_btn = QPushButton(strings["next_q"])
        self.next_btn.setCursor(Qt.PointingHandCursor)
        self.next_btn.setVisible(False)
        self.next_btn.setStyleSheet(
            "background: #10b981; color: white; font-weight: bold; padding: 8px 16px; border-radius: 6px;"
        )
        self.next_btn.clicked.connect(self._next)

        row.addWidget(self.check_btn)
        row.addWidget(self.next_btn)
        layout.addLayout(row)

        self._show_question()

    def _pair(self, card: dict) -> tuple[str, str]:
        f = card.get("front", "").strip()
        b = card.get("back", "").strip()
        return (b, f) if self.swapped else (f, b)

    def _show_question(self):
        if self.idx >= len(self.questions):
            QMessageBox.information(
                self,
                self.strings["quiz_title"],
                f"{self.score} / {len(self.questions)}",
            )
            self.accept()
            return
        q, _ = self._pair(self.questions[self.idx])
        self.status_lbl.setText(f"{self.idx + 1} / {len(self.questions)}  ·  Score: {self.score}")
        self.word_lbl.setText(q)
        apply_widget_direction(self.word_lbl, q)
        self.ans_edit.clear()
        apply_widget_direction(self.ans_edit, "")
        self.feedback_lbl.setText("")
        self.check_btn.setVisible(True)
        self.next_btn.setVisible(False)
        self.ans_edit.setFocus()

    def _check(self):
        _, expected = self._pair(self.questions[self.idx])
        user_ans = self.ans_edit.text().strip().lower()
        exp_clean = expected.strip().lower()
        if user_ans and (user_ans == exp_clean or user_ans in exp_clean):
            self.score += 1
            self.feedback_lbl.setText(self.strings["correct"])
            self.feedback_lbl.setStyleSheet("color: #34d399; font-size: 13px; font-weight: bold;")
        else:
            self.feedback_lbl.setText(self.strings["wrong"].format(ans=expected))
            self.feedback_lbl.setStyleSheet("color: #f87171; font-size: 13px; font-weight: bold;")
        self.check_btn.setVisible(False)
        self.next_btn.setVisible(True)

    def _next(self):
        self.idx += 1
        self._show_question()


class CardsGridContainer(QWidget):
    """حاوية شبكة البطاقات مع إعادة توزيع الأعمدة تلقائياً."""

    def __init__(self, on_resize_cols, parent=None):
        super().__init__(parent)
        self.on_resize_cols = on_resize_cols
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(6, 6, 6, 6)
        self.grid.setHorizontalSpacing(8)
        self.grid.setVerticalSpacing(8)
        self._last_cols = 0

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cols = max(1, event.size().width() // CELL_W)
        if cols != self._last_cols:
            self._last_cols = cols
            self.on_resize_cols(cols)


class SWCMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang = "ar"
        self.elevenlabs_api_key = ""
        self.voice_id = DEFAULT_VOICE_ID
        self.cards_data: list[dict] = []
        self.card_widgets: list[FlashcardWidget] = []
        self.focused_card: FlashcardWidget | None = None
        self.cols = 3
        self.mode = "normal"  # "normal" | "edit" | "remove"
        self.swapped = False
        self._audio_tmp_path: str | None = None

        self.player = None
        self.audio_out = None
        if HAS_MEDIA and QMediaPlayer is not None and QAudioOutput is not None:
            try:
                self.player = QMediaPlayer(self)
                self.audio_out = QAudioOutput(self)
                self.player.setAudioOutput(self.audio_out)
            except Exception:
                self.player = None
                self.audio_out = None

        self.setWindowTitle(I18N[self.lang]["app_title"])
        self.resize(1240, 800)
        self.setMinimumSize(640, 540)
        self.setStyleSheet(f"background-color: {BG_HEX};")

        self._load_settings()
        self._build_ui()
        self._apply_language()
        self._load_cards()
        self._setup_shortcuts()

    @property
    def s(self) -> dict:
        return I18N[self.lang]

    def _setup_shortcuts(self):
        QShortcut(QKeySequence(Qt.Key_Escape), self, activated=lambda: self.set_mode("normal"))

    def _load_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                if isinstance(cfg, dict):
                    self.elevenlabs_api_key = str(cfg.get("elevenlabs_api_key", "") or "").strip()
                    self.voice_id = str(cfg.get("voice_id", DEFAULT_VOICE_ID) or DEFAULT_VOICE_ID).strip()
                    if cfg.get("lang") in ("ar", "en"):
                        self.lang = cfg["lang"]
            except Exception:
                pass

    def _save_settings(self):
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "elevenlabs_api_key": self.elevenlabs_api_key,
                    "voice_id": self.voice_id,
                    "lang": self.lang,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )

    def _prompt_elevenlabs_key(self, force_prompt: bool = False) -> bool:
        if self.elevenlabs_api_key and not force_prompt:
            return True
        key, ok = QInputDialog.getText(
            self,
            self.s["api_prompt_title"],
            self.s["api_prompt_label"],
            QLineEdit.Password,
            self.elevenlabs_api_key,
        )
        if not ok:
            return False
        cleaned = key.strip()
        if not cleaned:
            QMessageBox.warning(self, self.s["api_prompt_title"], self.s["api_missing"])
            return False
        self.elevenlabs_api_key = cleaned
        self._save_settings()
        return True

    def _speak_text_elevenlabs(self, text: str):
        clean = (text or "").strip()
        if not clean:
            QMessageBox.information(self, self.s["speak"], self.s["nothing_to_speak"])
            return
        if not self.player or not self.audio_out:
            QMessageBox.warning(self, self.s["speak"], self.s["media_missing"])
            return
        if not self._prompt_elevenlabs_key():
            return

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}"
        payload = json.dumps(
            {
                "text": clean,
                "model_id": "eleven_multilingual_v2",
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={
                "xi-api-key": self.elevenlabs_api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
        )

        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                audio_bytes = resp.read()
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8", errors="ignore")
            except Exception:
                pass
            QMessageBox.warning(self, self.s["speak"], self.s["tts_error"].format(err=f"HTTP {e.code} {err_body}"))
            return
        except Exception as e:
            QMessageBox.warning(self, self.s["speak"], self.s["tts_error"].format(err=str(e)))
            return

        try:
            if self._audio_tmp_path and os.path.exists(self._audio_tmp_path):
                try:
                    os.remove(self._audio_tmp_path)
                except Exception:
                    pass
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
            tmp.write(audio_bytes)
            tmp.close()
            self._audio_tmp_path = tmp.name

            self.player.stop()
            self.player.setSource(QUrl.fromLocalFile(self._audio_tmp_path))
            self.audio_out.setVolume(1.0)
            self.player.play()
        except Exception as e:
            QMessageBox.warning(self, self.s["speak"], self.s["tts_error"].format(err=str(e)))

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        header = QFrame()
        header.setStyleSheet("background-color: #181825;")
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 12, 20, 12)

        center_box = QVBoxLayout()
        center_box.setSpacing(2)
        self.title_lbl = QLabel()
        self.title_lbl.setAlignment(Qt.AlignCenter)
        self.title_lbl.setStyleSheet("font-size: 22px; font-weight: bold; color: #cdd6f4;")
        center_box.addWidget(self.title_lbl)

        self.count_lbl = QLabel()
        self.count_lbl.setAlignment(Qt.AlignCenter)
        self.count_lbl.setStyleSheet("font-size: 12px; color: #7f849c;")
        center_box.addWidget(self.count_lbl)

        self.lang_btn = QPushButton()
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setStyleSheet(
            "background: #313244; color: #cdd6f4; font-weight: bold; padding: 6px 12px; border-radius: 6px;"
        )
        self.lang_btn.clicked.connect(self._toggle_language)

        h_layout.addStretch()
        h_layout.addLayout(center_box)
        h_layout.addStretch()
        h_layout.addWidget(self.lang_btn)
        main_layout.addWidget(header)

        # Row 1: Add / Edit / Remove / Study / Quiz / Swap / Shuffle / Speak / Key
        bar1 = QHBoxLayout()
        bar1.setContentsMargins(24, 10, 24, 4)
        bar1.setSpacing(8)

        self.add_btn = self._mk_btn("#3b82f6", "#2563eb", self.open_add_dialog)
        self.edit_btn = self._mk_btn("#f59e0b", "#d97706", lambda: self.toggle_mode("edit"))
        self.remove_btn = self._mk_btn("#ef4444", "#dc2626", lambda: self.toggle_mode("remove"))
        self.study_btn = self._mk_btn("#8b5cf6", "#7c3aed", self._open_study)
        self.quiz_btn = self._mk_btn("#06b6d4", "#0891b2", self._open_quiz)
        self.swap_btn = self._mk_btn("#45475a", "#585b70", self._toggle_swap)
        self.shuffle_btn = self._mk_btn("#45475a", "#585b70", self._shuffle_cards)
        self.speak_btn = self._mk_btn("#10b981", "#059669", self._speak_active_card)
        self.key_btn = self._mk_btn("#313244", "#45475a", lambda: self._prompt_elevenlabs_key(force_prompt=True))

        self.cancel_btn = self._mk_btn("#45475a", "#585b70", lambda: self.set_mode("normal"))
        self.cancel_btn.setVisible(False)

        self.mode_lbl = QLabel("")
        self.mode_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #f9e2af;")

        for b in (
            self.add_btn,
            self.edit_btn,
            self.remove_btn,
            self.study_btn,
            self.quiz_btn,
            self.swap_btn,
            self.shuffle_btn,
            self.speak_btn,
            self.key_btn,
            self.cancel_btn,
        ):
            bar1.addWidget(b)
        bar1.addStretch()
        bar1.addWidget(self.mode_lbl)
        main_layout.addLayout(bar1)

        # Row 2: Deck filter + Search + Filters + Import/Export
        bar2 = QHBoxLayout()
        bar2.setContentsMargins(24, 4, 24, 8)
        bar2.setSpacing(8)

        self.deck_combo = QComboBox()
        self.deck_combo.setMinimumWidth(145)
        self.deck_combo.setStyleSheet(
            "background: #313244; color: #cdd6f4; padding: 6px 10px; border-radius: 6px; font-size: 12px;"
        )
        self.deck_combo.currentTextChanged.connect(lambda _t: self._rebuild_visible_cards())

        self.search_input = QLineEdit()
        self.search_input.setStyleSheet(
            "background: #313244; color: white; padding: 6px 10px; border-radius: 6px; font-size: 12px;"
        )
        self.search_input.textChanged.connect(lambda _t: self._rebuild_visible_cards())

        self.only_ex_chk = QCheckBox()
        self.only_ex_chk.setStyleSheet("color: #cdd6f4; font-size: 12px;")
        self.only_ex_chk.stateChanged.connect(lambda _s: self._rebuild_visible_cards())

        self.only_due_chk = QCheckBox()
        self.only_due_chk.setStyleSheet("color: #cdd6f4; font-size: 12px;")
        self.only_due_chk.stateChanged.connect(lambda _s: self._rebuild_visible_cards())

        self.exp_json_btn = self._mk_small_btn(self._export_json)
        self.imp_json_btn = self._mk_small_btn(self._import_json)
        self.exp_csv_btn = self._mk_small_btn(self._export_csv)
        self.imp_csv_btn = self._mk_small_btn(self._import_csv)

        bar2.addWidget(self.deck_combo)
        bar2.addWidget(self.search_input, stretch=1)
        bar2.addWidget(self.only_ex_chk)
        bar2.addWidget(self.only_due_chk)
        bar2.addWidget(self.exp_json_btn)
        bar2.addWidget(self.imp_json_btn)
        bar2.addWidget(self.exp_csv_btn)
        bar2.addWidget(self.imp_csv_btn)
        main_layout.addLayout(bar2)

        # Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet(f"background-color: {BG_HEX};")

        self.grid_container = CardsGridContainer(self._on_cols_changed)
        scroll.setWidget(self.grid_container)
        main_layout.addWidget(scroll, stretch=1)

    def _mk_btn(self, bg: str, hover: str, slot):
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            f"QPushButton {{ background: {bg}; color: white; font-weight: bold; font-size: 12px; padding: 7px 14px; border-radius: 6px; }}"
            f"QPushButton:hover {{ background: {hover}; }}"
        )
        btn.clicked.connect(slot)
        return btn

    def _mk_small_btn(self, slot):
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            "QPushButton { background: #313244; color: #cdd6f4; font-size: 11px; padding: 6px 10px; border-radius: 6px; }"
            "QPushButton:hover { background: #45475a; }"
        )
        btn.clicked.connect(slot)
        return btn

    def _toggle_language(self):
        self.lang = "en" if self.lang == "ar" else "ar"
        self._save_settings()
        self._apply_language()

    def _apply_language(self):
        s = self.s
        self.setLayoutDirection(Qt.RightToLeft if self.lang == "ar" else Qt.LeftToRight)
        self.setWindowTitle(s["app_title"])
        self.title_lbl.setText(s["app_title"])
        self.lang_btn.setText(s["lang_btn"])
        self.add_btn.setText(s["add"])
        self.edit_btn.setText(s["edit"])
        self.remove_btn.setText(s["remove"])
        self.study_btn.setText(s["study"])
        self.quiz_btn.setText(s["quiz"])
        self.swap_btn.setText(s["swap_sides"])
        self.shuffle_btn.setText(s["shuffle"])
        self.speak_btn.setText(s["speak"])
        self.key_btn.setText(s["set_key"])
        self.cancel_btn.setText(s["cancel"])
        self.search_input.setPlaceholderText(s["search_ph"])
        self.only_ex_chk.setText(s["only_examples"])
        self.only_due_chk.setText(s["only_due"])
        self.exp_json_btn.setText(s["export_json"])
        self.imp_json_btn.setText(s["import_json"])
        self.exp_csv_btn.setText(s["export_csv"])
        self.imp_csv_btn.setText(s["import_csv"])
        self._refresh_decks_combo()
        self._update_count()
        if self.mode == "edit":
            self.mode_lbl.setText(s["pick_edit"])
        elif self.mode == "remove":
            self.mode_lbl.setText(s["pick_remove"])

    def _refresh_decks_combo(self):
        current = self.deck_combo.currentText()
        decks = sorted({(c.get("deck") or "General").strip() for c in self.cards_data})
        all_label = self.s["all_decks"]
        self.deck_combo.blockSignals(True)
        self.deck_combo.clear()
        self.deck_combo.addItem(all_label)
        for d in decks:
            self.deck_combo.addItem(d)
        idx = self.deck_combo.findText(current)
        self.deck_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.deck_combo.blockSignals(False)

    def _filtered_cards(self) -> list[dict]:
        selected_deck = self.deck_combo.currentText()
        all_label = self.s["all_decks"]
        q = self.search_input.text().strip().lower()
        only_ex = self.only_ex_chk.isChecked()
        only_due = self.only_due_chk.isChecked()

        out = []
        for c in self.cards_data:
            deck = (c.get("deck") or "General").strip()
            if selected_deck and selected_deck != all_label and deck != selected_deck:
                continue
            if only_ex and not (c.get("example") or "").strip():
                continue
            if only_due and not is_card_due(c):
                continue
            if q:
                hay = f"{c.get('front', '')} {c.get('example', '')} {c.get('back', '')} {deck}".lower()
                if q not in hay:
                    continue
            out.append(c)
        return out

    def _on_cols_changed(self, cols: int):
        self.cols = cols
        self._relayout_cards()

    def set_mode(self, mode: str):
        self.mode = mode
        if mode == "normal":
            self.mode_lbl.setText("")
            self.cancel_btn.setVisible(False)
            cursor = Qt.PointingHandCursor
        elif mode == "edit":
            self.mode_lbl.setText(self.s["pick_edit"])
            self.mode_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #fbbf24;")
            self.cancel_btn.setVisible(True)
            cursor = Qt.CrossCursor
        else:
            self.mode_lbl.setText(self.s["pick_remove"])
            self.mode_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #f87171;")
            self.cancel_btn.setVisible(True)
            cursor = Qt.ForbiddenCursor

        for card in self.card_widgets:
            card.setCursor(cursor)

    def toggle_mode(self, mode: str):
        if not self.card_widgets:
            QMessageBox.information(self, "SWC", self.s["no_cards"])
            return
        self.set_mode("normal" if self.mode == mode else mode)

    def _toggle_swap(self):
        self.swapped = not self.swapped
        for card in self.card_widgets:
            card.set_options(swapped=self.swapped)

    def _shuffle_cards(self):
        random.shuffle(self.cards_data)
        self._save_cards()
        self._rebuild_visible_cards()

    def _on_card_focused(self, card_widget: FlashcardWidget):
        self.focused_card = card_widget

    def _speak_active_card(self):
        target = self.focused_card if (self.focused_card in self.card_widgets) else (self.card_widgets[0] if self.card_widgets else None)
        if target is None:
            return
        self._speak_text_elevenlabs(target.active_spoken_text())

    def _open_study(self):
        pool = self._filtered_cards() or list(self.cards_data)
        if not pool:
            QMessageBox.information(self, "SWC", self.s["no_cards"])
            return

        def on_rated(_card):
            self._save_cards()
            self._update_count()

        dlg = StudyDialog(self.s, pool, self.swapped, on_rated, self._speak_text_elevenlabs, parent=self)
        dlg.exec()
        self._rebuild_visible_cards()

    def _open_quiz(self):
        pool = self._filtered_cards() or list(self.cards_data)
        if not pool:
            QMessageBox.information(self, "SWC", self.s["no_cards"])
            return
        dlg = QuizDialog(self.s, pool, self.swapped, parent=self)
        dlg.exec()

    def open_add_dialog(self):
        self.set_mode("normal")
        dlg = CardDialog(self.s, is_edit=False, on_save=self._add_card_data, parent=self)
        dlg.exec()

    def _add_card_data(self, deck: str, front: str, example: str, back: str):
        item = {
            "deck": deck,
            "front": front,
            "example": example,
            "back": back,
            "due_at": now_ts(),
        }
        self.cards_data.append(item)
        self._save_cards()
        self._refresh_decks_combo()
        self._rebuild_visible_cards()
        self._update_count()

    def _on_card_click(self, card_widget: FlashcardWidget) -> bool:
        if self.mode == "normal":
            return False

        target_data = card_widget.card_data
        if target_data not in self.cards_data:
            return False

        if self.mode == "edit":
            def save_edit(deck: str, front: str, example: str, back: str):
                target_data["deck"] = deck
                target_data["front"] = front
                target_data["example"] = example
                target_data["back"] = back
                self._save_cards()
                self._refresh_decks_combo()
                self._rebuild_visible_cards()
                self.set_mode("normal")

            dlg = CardDialog(self.s, is_edit=True, on_save=save_edit, initial=target_data, parent=self)
            dlg.exec()
            return True

        if self.mode == "remove":
            ans = QMessageBox.question(
                self,
                self.s["remove"],
                self.s["confirm_del"],
                QMessageBox.Yes | QMessageBox.No,
            )
            if ans == QMessageBox.Yes:
                self._create_backup()
                self.cards_data.remove(target_data)
                self._save_cards()
                self._refresh_decks_combo()
                self._rebuild_visible_cards()
                self._update_count()
                if not self.card_widgets:
                    self.set_mode("normal")
            return True

        return False

    def _rebuild_visible_cards(self):
        for w in self.card_widgets:
            w.setParent(None)
            w.deleteLater()
        self.card_widgets.clear()
        self.focused_card = None

        cursor = (
            Qt.PointingHandCursor
            if self.mode == "normal"
            else (Qt.CrossCursor if self.mode == "edit" else Qt.ForbiddenCursor)
        )
        for c in self._filtered_cards():
            w = FlashcardWidget(
                c,
                self._on_card_click,
                on_focus_cb=self._on_card_focused,
                swapped=self.swapped,
                hide_back=False,
            )
            w.setCursor(cursor)
            self.card_widgets.append(w)

        if self.card_widgets:
            self.focused_card = self.card_widgets[0]
        self._relayout_cards()

    def _relayout_cards(self):
        grid = self.grid_container.grid
        while grid.count():
            item = grid.takeAt(0)
            if item.widget():
                item.widget().setParent(None)

        cols = max(1, self.cols)
        for i, card in enumerate(self.card_widgets):
            card.setParent(self.grid_container)
            grid.addWidget(card, i // cols, i % cols, Qt.AlignHCenter)

    def _update_count(self):
        total = len(self.cards_data)
        due = sum(1 for c in self.cards_data if is_card_due(c))
        self.count_lbl.setText(f"{self.s['cards_count'].format(n=total)}  {self.s['due_count'].format(d=due)}")

    def _create_backup(self):
        if not os.path.exists(DATA_FILE):
            return
        os.makedirs(BACKUP_DIR, exist_ok=True)
        stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(DATA_FILE, os.path.join(BACKUP_DIR, f"swc_backup_{stamp}.json"))

    def _export_json(self):
        path, _ = QFileDialog.getSaveFileName(self, self.s["export_json"], "swc_export.json", "JSON (*.json)")
        if not path:
            return
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.cards_data, f, ensure_ascii=False, indent=2)
        QMessageBox.information(self, self.s["export_json"], self.s["exported"].format(path=path))

    def _import_json(self):
        path, _ = QFileDialog.getOpenFileName(self, self.s["import_json"], "", "JSON (*.json)")
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            rows = json.load(f)
        if not isinstance(rows, list):
            return
        self._create_backup()
        added = 0
        for r in rows:
            if isinstance(r, dict) and r.get("front") and r.get("back"):
                self.cards_data.append(
                    {
                        "deck": (r.get("deck") or "General").strip(),
                        "front": str(r["front"]).strip(),
                        "example": str(r.get("example", "")).strip(),
                        "back": str(r["back"]).strip(),
                        "due_at": float(r.get("due_at", now_ts()) or now_ts()),
                    }
                )
                added += 1
        self._save_cards()
        self._refresh_decks_combo()
        self._rebuild_visible_cards()
        self._update_count()
        QMessageBox.information(self, self.s["import_json"], self.s["imported"].format(n=added))

    def _export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, self.s["export_csv"], "swc_export.csv", "CSV (*.csv)")
        if not path:
            return
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["deck", "front", "example", "back"])
            for c in self.cards_data:
                writer.writerow([c.get("deck", "General"), c.get("front", ""), c.get("example", ""), c.get("back", "")])
        QMessageBox.information(self, self.s["export_csv"], self.s["exported"].format(path=path))

    def _import_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, self.s["import_csv"], "", "CSV (*.csv)")
        if not path:
            return
        self._create_backup()
        added = 0
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                front = (row.get("front") or "").strip()
                back = (row.get("back") or "").strip()
                if front and back:
                    self.cards_data.append(
                        {
                            "deck": (row.get("deck") or "General").strip() or "General",
                            "front": front,
                            "example": (row.get("example") or "").strip(),
                            "back": back,
                            "due_at": now_ts(),
                        }
                    )
                    added += 1
        self._save_cards()
        self._refresh_decks_combo()
        self._rebuild_visible_cards()
        self._update_count()
        QMessageBox.information(self, self.s["import_csv"], self.s["imported"].format(n=added))

    def _save_cards(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.cards_data, f, ensure_ascii=False, indent=2)

    def _load_cards(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                if isinstance(raw, list):
                    for item in raw:
                        if isinstance(item, dict):
                            self.cards_data.append(
                                {
                                    "deck": (item.get("deck") or "General").strip() or "General",
                                    "front": str(item.get("front", "")),
                                    "example": str(item.get("example", "")),
                                    "back": str(item.get("back", "")),
                                    "due_at": float(item.get("due_at", 0.0) or 0.0),
                                }
                            )
            except Exception as e:
                print("خطأ في تحميل البطاقات:", e)
        self._refresh_decks_combo()
        self._rebuild_visible_cards()
        self._update_count()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = SWCMainWindow()
    win.show()
    sys.exit(app.exec())
