
import random
import sys
import time
from pathlib import Path

from PyQt5.QtCore import QPoint, QSettings, Qt, QTimer
from PyQt5.QtGui import QPixmap, QTransform
from PyQt5.QtWidgets import QApplication, QLabel, QLineEdit, QInputDialog, QMenu, QWidget

APP_NAME = 'PixelDesktopCat'
ORG_NAME = 'DesktopPets'

PET_OPTIONS = {
    'orange_cat': 'Turuncu kedi',
    'black_white_cat': 'Siyah-beyaz kedi',
    'wolf': 'Kurt',
    'bear': 'Ayı',
    'cow': 'İnek',
    'love_cat': 'Aşk kedisi',
}

BASE_SPEECHES = {
    'orange_cat': ['Miyav!', 'Pati kontrol tamam.', 'Mama zamanı!', 'Sen kod yaz, ben geziyim.', 'Bir pencere kenarı bulalım.'],
    'black_white_cat': ['Mrrp!', 'Siyah beyaz ama karizma full.', 'Pati mod aktif.', 'Beni sevdin mi?', 'Monitörler arası devriye bende.'],
    'wolf': ['Auu!', 'Sürüyü ben korurum.', 'Gece modu açıldı.', 'Rüzgarı hissettim.', 'Uzak ekranlara gidiyorum.'],
    'bear': ['Hımm!', 'Bal var mı?', 'Kış uykusu kısa sürdü.', 'Güçlü ama tatlıyım.', 'Biraz oturup dinlenelim.'],
    'cow': ['Möö!', 'Süt molası zamanı.', 'Çayır nerede?', 'Usul usul geziyorum.', 'Bugün çok sevimliyim möö.'],
}

PET_DOUBLE_CLICK = {
    'orange_cat': 'Miyav miyav!',
    'black_white_cat': 'Mrrp mrrp!',
    'wolf': 'Auuuu!',
    'bear': 'Huuup!',
    'cow': 'Mööö!',
}

PET_INTRO = {
    'orange_cat': 'Turuncu kedi göreve hazır!',
    'black_white_cat': 'Siyah-beyaz pati geldi!',
    'wolf': 'Kurt hazır, gözüm üstünde.',
    'bear': 'Ayı geldi, ortam güvende.',
    'cow': 'İnek geldi möö!',
}

PET_SLEEP = {
    'orange_cat': 'Zzz...',
    'black_white_cat': 'Prr... uyku vakti.',
    'wolf': 'Auu... biraz kestireyim.',
    'bear': 'Mini kış uykusu...',
    'cow': 'Möö... biraz uzanayım.',
}

PET_WAKE = {
    'orange_cat': 'Uyandım!',
    'black_white_cat': 'Pati gücüyle uyandım!',
    'wolf': 'Ayaktayım, sürü tamam.',
    'bear': 'Uyandım, bal var mı?',
    'cow': 'Möö, kalktım!',
}


def resource_path(relative_path: str) -> Path:
    base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
    return base / relative_path


class DesktopPet(QWidget):
    PET_W = 192
    PET_H = 160
    WINDOW_W = 250
    WINDOW_H = 235
    GRAVITY = 2300.0
    MAX_FALL_SPEED = 1800.0
    THROW_FACTOR = 0.30
    BOUNCE_FACTOR = 0.20

    def __init__(self):
        super().__init__()
        self.settings = QSettings(ORG_NAME, APP_NAME)
        self.direction = int(self.settings.value('direction', -1))
        self.state = 'walk'
        self.walk_frame = 0
        self.steps_remaining = random.randint(240, 520)
        self.dragging = False
        self.drag_offset = QPoint()
        self.drag_samples = []
        self.falling = False
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.physics_x = 0.0
        self.physics_y = 0.0
        self.last_physics_time = time.perf_counter()
        self.speed_mode = self.settings.value('speed_mode', 'normal')
        self.walk_speed = {'slow': 1.4, 'normal': 2.4, 'fast': 4.0}.get(self.speed_mode, 2.4)
        self.current_pet = self.settings.value('pet_type', 'orange_cat')
        if self.current_pet not in PET_OPTIONS:
            self.current_pet = 'orange_cat'

        self.heart_particles = []
        self.heart_timer = None

        self.configure_window()
        self.create_widgets()
        self.load_pet_assets(self.current_pet)
        self.restore_or_place()
        self.create_timers()
        self.animate()
        if self.current_pet == 'love_cat' and not self.ensure_love_cat_ready(show_locked_message=False):
            self.load_pet_assets('orange_cat')
            self.current_pet = 'orange_cat'

    def configure_window(self):
        self.resize(self.WINDOW_W, self.WINDOW_H)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setWindowTitle('Pixel Desktop Pet')
        self.setToolTip('Sürükle, bırak ve masaüstünde dolaştır!')

    def create_widgets(self):
        self.bubble = QLabel(self)
        self.bubble.setAlignment(Qt.AlignCenter)
        self.bubble.setStyleSheet(
            "QLabel { background: rgba(255,255,255,242); color:#34251c; border:2px solid #6c4b35; border-radius:12px; padding:7px 11px; font-family:'Segoe UI'; font-size:13px; font-weight:600; }"
        )
        self.bubble.hide()

        self.pet = QLabel(self)
        self.pet.setFixedSize(self.PET_W, self.PET_H)
        self.pet.setAlignment(Qt.AlignBottom | Qt.AlignHCenter)
        self.pet.move((self.WINDOW_W - self.PET_W) // 2, self.WINDOW_H - self.PET_H)

    def create_timers(self):
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.animate)
        self.animation_timer.start(105)

        self.motion_timer = QTimer(self)
        self.motion_timer.timeout.connect(self.update_motion)
        self.motion_timer.start(16)

        self.behavior_timer = QTimer(self)
        self.behavior_timer.timeout.connect(self.choose_behavior)
        self.behavior_timer.start(5500)

        self.talk_timer = QTimer(self)
        self.talk_timer.timeout.connect(self.maybe_talk)
        self.talk_timer.start(7000)

        self.save_timer = QTimer(self)
        self.save_timer.timeout.connect(self.save_position)
        self.save_timer.start(5000)

        self.heart_timer = QTimer(self)
        self.heart_timer.timeout.connect(self.update_hearts)
        self.heart_timer.start(60)

    def love_name(self):
        return self.settings.value('love_name', 'aşkım')

    def love_password(self):
        return '232345'

    def build_love_lines(self):
        name = self.love_name().strip() or 'aşkım'
        return [
            f'Seni çok seviyorum {name} 💖',
            f'İyi ki varsın {name} 💕',
            f'Kalbim hep seninle {name} 🫶',
            f'{name}, sen benim en güzelimsin 💘',
            f'Sana kocaman sarılmak istiyorum {name} 🤍',
            f'Öpücük yolladım {name} 😘',
        ]

    def get_speech_list(self, pet_key):
        if pet_key == 'love_cat':
            return self.build_love_lines()
        return BASE_SPEECHES.get(pet_key, ['Selam!'])

    def get_double_click_line(self):
        if self.current_pet == 'love_cat':
            return f'Seni çooook seviyorum {self.love_name()} 💗'
        return PET_DOUBLE_CLICK.get(self.current_pet, 'Selam!')

    def get_intro_line(self, pet_key):
        if pet_key == 'love_cat':
            return f'Aşk kedisi geldi 💖 Merhaba {self.love_name()}!'
        return PET_INTRO.get(pet_key, PET_OPTIONS.get(pet_key, 'Merhaba!'))

    def get_sleep_line(self, pet_key):
        if pet_key == 'love_cat':
            return f'Tatlı rüyalar {self.love_name()} 💞'
        return PET_SLEEP.get(pet_key, 'Zzz...')

    def get_wake_line(self, pet_key):
        if pet_key == 'love_cat':
            return f'Uyandım {self.love_name()} 💓'
        return PET_WAKE.get(pet_key, 'Uyandım!')

    def ask_text(self, title, label, text=''):
        value, ok = QInputDialog.getText(self, title, label, QLineEdit.Normal, text)
        return (value.strip(), ok)

    def ask_password(self, title, label):
        value, ok = QInputDialog.getText(self, title, label, QLineEdit.Password)
        return (value, ok)

    def setup_love_cat(self):
        current_name = self.love_name() if self.love_name() != 'aşkım' else ''
        name, ok = self.ask_text('Aşk Kedisi Ayarı', 'Sevgilinin adı / hitap şekli:', current_name)
        if not ok:
            return False
        if not name:
            name = 'aşkım'
        self.settings.setValue('love_name', name)
        return True

    def ensure_love_cat_ready(self, show_locked_message=True):
        saved_password = self.love_password()
        if not saved_password:
            return self.setup_love_cat()
        entered, ok = self.ask_password('Aşk Kedisi Kilidi', 'Aşk kedisini açmak için şifre gir:')
        if not ok:
            return False
        if entered != saved_password:
            if show_locked_message:
                self.say('Şifre yanlış 🔒')
            return False
        return True

    def open_love_cat_settings(self):
        if not self.ensure_love_cat_ready(show_locked_message=True):
            return
        current_name = self.love_name()
        name, ok = self.ask_text('Aşk Kedisi Ayarı', 'Yeni isim / hitap şekli:', current_name)
        if ok and name:
            self.settings.setValue('love_name', name)
        self.say(f'Aşk kedisi güncellendi {self.love_name()} 💞')
        self.spawn_hearts(count=5)

    def spawn_hearts(self, count=4):
        if self.current_pet != 'love_cat':
            return
        heart_choices = ['💖', '💕', '💗', '💘', '💞']
        for i in range(count):
            label = QLabel(random.choice(heart_choices), self)
            label.setStyleSheet('font-size: 18px; background: transparent;')
            start_x = random.randint(max(0, self.width() // 2 - 35), min(self.width() - 24, self.width() // 2 + 35))
            start_y = random.randint(55, 110)
            label.move(start_x, start_y)
            label.show()
            self.heart_particles.append({
                'label': label,
                'vx': random.choice([-2, -1, 1, 2]),
                'vy': -random.randint(2, 4),
                'life': random.randint(12, 20),
            })

    def update_hearts(self):
        alive = []
        for particle in self.heart_particles:
            label = particle['label']
            particle['life'] -= 1
            if particle['life'] <= 0:
                label.hide()
                label.deleteLater()
                continue
            label.move(label.x() + particle['vx'], label.y() + particle['vy'])
            alive.append(particle)
        self.heart_particles = alive

    def load_frame(self, relative_path: str) -> QPixmap:
        pixmap = QPixmap(str(resource_path(relative_path)))
        if pixmap.isNull():
            raise FileNotFoundError(f'Görsel bulunamadı: {relative_path}')
        return pixmap.scaled(self.PET_W, self.PET_H, Qt.KeepAspectRatio, Qt.FastTransformation)

    def load_pet_assets(self, pet_type: str):
        pet_folder = f'assets/{pet_type}'
        self.walk_frames = [self.load_frame(f'{pet_folder}/walk_{i}.png') for i in range(1, 7)]
        self.idle_frame = self.load_frame(f'{pet_folder}/idle.png')
        self.sleep_frame = self.load_frame(f'{pet_folder}/sleep.png')
        self.current_pet = pet_type
        self.settings.setValue('pet_type', pet_type)
        self.animate()

    def screen_for_point(self, point: QPoint):
        screen = QApplication.screenAt(point)
        if screen is not None:
            return screen
        screens = QApplication.screens()
        if not screens:
            return QApplication.primaryScreen()
        return min(screens, key=lambda item: (item.geometry().center().x() - point.x()) ** 2 + (item.geometry().center().y() - point.y()) ** 2)

    def current_screen(self):
        return self.screen_for_point(self.frameGeometry().center())

    def floor_y(self, screen=None):
        screen = screen or self.current_screen()
        return screen.availableGeometry().bottom() - self.height() + 1

    def sorted_screens(self):
        return sorted(QApplication.screens(), key=lambda s: (s.geometry().center().x(), s.geometry().center().y()))

    def next_screen(self, direction):
        screens = self.sorted_screens()
        if len(screens) <= 1:
            return None
        current = self.current_screen()
        try:
            index = screens.index(current)
        except ValueError:
            index = 0
        return screens[(index + (1 if direction > 0 else -1)) % len(screens)]

    def cross_to_next_screen(self):
        target = self.next_screen(self.direction)
        if target is None:
            self.direction *= -1
            return
        g = target.availableGeometry()
        new_x = g.left() - 8 if self.direction > 0 else g.right() - self.width() + 8
        self.move(new_x, g.bottom() - self.height() + 1)

    def restore_or_place(self):
        sx = self.settings.value('x')
        sy = self.settings.value('y')
        if sx is not None and sy is not None:
            point = QPoint(int(sx), int(sy))
            screen = self.screen_for_point(point)
            g = screen.availableGeometry()
            x = min(max(point.x(), g.left()), g.right() - self.width() + 1)
            self.move(x, g.bottom() - self.height() + 1)
            return
        g = QApplication.primaryScreen().availableGeometry()
        self.move(g.right() - self.width() - 12, g.bottom() - self.height() + 1)

    def save_position(self):
        if self.dragging or self.falling:
            return
        self.settings.setValue('x', self.x())
        self.settings.setValue('y', self.y())
        self.settings.setValue('direction', self.direction)
        self.settings.setValue('speed_mode', self.speed_mode)
        self.settings.setValue('pet_type', self.current_pet)

    def oriented(self, pixmap):
        return pixmap.transformed(QTransform().scale(-1, 1), Qt.FastTransformation) if self.direction > 0 else pixmap

    def animate(self):
        if self.falling:
            self.pet.setPixmap(self.oriented(self.idle_frame))
        elif self.state == 'walk':
            self.walk_frame = (self.walk_frame + 1) % len(self.walk_frames)
            self.pet.setPixmap(self.oriented(self.walk_frames[self.walk_frame]))
        elif self.state == 'sleep':
            self.pet.setPixmap(self.oriented(self.sleep_frame))
        else:
            self.pet.setPixmap(self.oriented(self.idle_frame))

    def update_motion(self):
        now = time.perf_counter()
        dt = min(now - self.last_physics_time, 0.05)
        self.last_physics_time = now
        if self.dragging:
            return
        if self.falling:
            self.update_fall(dt)
            return
        if self.state != 'walk':
            return
        screen = self.current_screen()
        g = screen.availableGeometry()
        new_x = self.x() + self.direction * self.walk_speed
        if self.direction < 0 and new_x <= g.left() - 10:
            self.cross_to_next_screen()
            return
        if self.direction > 0 and new_x + self.width() >= g.right() + 10:
            self.cross_to_next_screen()
            return
        self.move(round(new_x), self.floor_y(screen))
        self.steps_remaining -= 1
        if self.steps_remaining <= 0:
            self.state = 'idle'
            self.steps_remaining = random.randint(220, 450)

    def begin_fall(self, velocity_x=0.0, velocity_y=0.0):
        self.dragging = False
        self.falling = True
        self.state = 'idle'
        self.velocity_x = max(-900.0, min(900.0, float(velocity_x)))
        self.velocity_y = max(-700.0, min(1000.0, float(velocity_y)))
        self.physics_x = float(self.x())
        self.physics_y = float(self.y())
        self.last_physics_time = time.perf_counter()

    def update_fall(self, dt):
        self.velocity_y = min(self.MAX_FALL_SPEED, self.velocity_y + self.GRAVITY * dt)
        self.physics_x += self.velocity_x * dt
        self.physics_y += self.velocity_y * dt
        center = QPoint(round(self.physics_x + self.width() / 2), round(self.physics_y + self.height() / 2))
        screen = self.screen_for_point(center)
        g = screen.availableGeometry()
        left_limit = g.left() - self.width() + 45
        right_limit = g.right() - 45
        if self.physics_x < left_limit:
            self.physics_x = left_limit
            self.velocity_x = abs(self.velocity_x) * 0.45
        elif self.physics_x > right_limit:
            self.physics_x = right_limit
            self.velocity_x = -abs(self.velocity_x) * 0.45
        floor = g.bottom() - self.height() + 1
        if self.physics_y >= floor:
            self.physics_y = float(floor)
            if abs(self.velocity_y) > 350:
                self.velocity_y = -abs(self.velocity_y) * self.BOUNCE_FACTOR
                self.velocity_x *= 0.70
            else:
                self.falling = False
                self.velocity_x = 0.0
                self.velocity_y = 0.0
                self.state = 'idle'
                self.steps_remaining = random.randint(240, 500)
                QTimer.singleShot(850, self.resume_walking)
        self.move(round(self.physics_x), round(self.physics_y))

    def resume_walking(self):
        if not self.dragging and not self.falling and self.state == 'idle':
            self.state = 'walk'

    def choose_behavior(self):
        if self.dragging or self.falling:
            return
        value = random.random()
        if self.state == 'sleep':
            if value < 0.35:
                self.state = 'idle'
                self.say(self.get_wake_line(self.current_pet))
                if self.current_pet == 'love_cat':
                    self.spawn_hearts(count=3)
            return
        if value < 0.13:
            self.state = 'sleep'
            self.say(self.get_sleep_line(self.current_pet))
        elif value < 0.60:
            self.state = 'walk'
            self.steps_remaining = random.randint(220, 520)
            self.direction = self.direction * -1 if random.random() < 0.30 else self.direction
        else:
            self.state = 'idle'

    def maybe_talk(self):
        if self.state == 'sleep' or self.dragging or self.falling:
            return
        if random.random() < 0.60:
            self.say(random.choice(self.get_speech_list(self.current_pet)))
            if self.current_pet == 'love_cat':
                self.spawn_hearts(count=4)

    def say(self, text):
        self.bubble.setText(text)
        self.bubble.adjustSize()
        x = max(4, min((self.width() - self.bubble.width()) // 2, self.width() - self.bubble.width() - 4))
        self.bubble.move(x, 6)
        self.bubble.show()
        QTimer.singleShot(2500 if self.current_pet == 'love_cat' else 2300, self.bubble.hide)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.falling = False
            self.state = 'idle'
            self.drag_offset = event.globalPos() - self.frameGeometry().topLeft()
            self.drag_samples = [(time.perf_counter(), event.globalPos())]
            event.accept()

    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self.drag_offset)
            now = time.perf_counter()
            self.drag_samples.append((now, event.globalPos()))
            self.drag_samples = [s for s in self.drag_samples if now - s[0] <= 0.14]
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        velocity_x = 0.0
        velocity_y = 0.0
        if len(self.drag_samples) >= 2:
            t0, p0 = self.drag_samples[0]
            t1, p1 = self.drag_samples[-1]
            elapsed = max(t1 - t0, 0.001)
            velocity_x = (p1.x() - p0.x()) / elapsed * self.THROW_FACTOR
            velocity_y = (p1.y() - p0.y()) / elapsed * self.THROW_FACTOR
        self.drag_samples.clear()
        self.begin_fall(velocity_x, velocity_y)
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.falling = False
            self.state = 'idle'
            self.say(self.get_double_click_line())
            if self.current_pet == 'love_cat':
                self.spawn_hearts(count=5)

    def set_speed(self, mode):
        self.speed_mode = mode
        self.walk_speed = {'slow': 1.4, 'normal': 2.4, 'fast': 4.0}[mode]
        self.settings.setValue('speed_mode', mode)

    def change_pet(self, pet_key):
        if pet_key == 'love_cat':
            if not self.ensure_love_cat_ready(show_locked_message=True):
                return
        self.load_pet_assets(pet_key)
        self.state = 'idle'
        self.say(self.get_intro_line(pet_key))
        if pet_key == 'love_cat':
            self.spawn_hearts(count=5)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        walk_action = menu.addAction('Yürüt')
        sit_action = menu.addAction('Oturt')
        sleep_action = menu.addAction('Uyut')
        talk_action = menu.addAction('Konuştur')
        drop_action = menu.addAction('Havaya bırak')
        next_screen_action = menu.addAction('Diğer ekrana gönder')

        pet_menu = menu.addMenu('Karakter seç')
        pet_actions = {}
        for key, title in PET_OPTIONS.items():
            act = pet_menu.addAction(title)
            act.setCheckable(True)
            act.setChecked(key == self.current_pet)
            pet_actions[act] = key

        love_settings_action = None
        if self.current_pet == 'love_cat':
            love_settings_action = menu.addAction('Aşk kedisi ayarları')

        speed_menu = menu.addMenu('Hız')
        speed_actions = {}
        for key, title in [('slow', 'Yavaş'), ('normal', 'Normal'), ('fast', 'Hızlı')]:
            act = speed_menu.addAction(title)
            act.setCheckable(True)
            act.setChecked(key == self.speed_mode)
            speed_actions[act] = key

        menu.addSeparator()
        quit_action = menu.addAction('Çıkış')
        selected = menu.exec_(event.globalPos())

        if selected == walk_action:
            self.falling = False
            self.state = 'walk'
            self.steps_remaining = random.randint(250, 520)
        elif selected == sit_action:
            self.falling = False
            self.state = 'idle'
        elif selected == sleep_action:
            self.falling = False
            self.state = 'sleep'
            self.say(self.get_sleep_line(self.current_pet))
        elif selected == talk_action:
            self.say(random.choice(self.get_speech_list(self.current_pet)))
            if self.current_pet == 'love_cat':
                self.spawn_hearts(count=4)
        elif selected == drop_action:
            self.begin_fall(random.randint(-180, 180), -320)
        elif selected == next_screen_action:
            self.cross_to_next_screen()
            self.state = 'walk'
        elif love_settings_action is not None and selected == love_settings_action:
            self.open_love_cat_settings()
        elif selected in pet_actions:
            self.change_pet(pet_actions[selected])
        elif selected in speed_actions:
            self.set_speed(speed_actions[selected])
        elif selected == quit_action:
            self.save_position()
            QApplication.quit()

    def closeEvent(self, event):
        self.save_position()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)
    app.setQuitOnLastWindowClosed(True)
    pet = DesktopPet()
    pet.show()
    return app.exec_()


if __name__ == '__main__':
    sys.exit(main())
