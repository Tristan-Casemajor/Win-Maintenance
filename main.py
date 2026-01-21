from kivy.config import Config
Config.set('graphics', 'resizable', '0')
Config.set('graphics', 'width', '720')
Config.set('graphics', 'height', '460')
Config.set('input', 'mouse', 'mouse,multitouch_on_demand')
from kivy.uix.relativelayout import RelativeLayout
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.behaviors import CoverBehavior # not use in this file but necessary for the kv file, do not remove
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line
from kivy.metrics import dp
from pyuac import main_requires_admin
import time
import threading
import os
import json
from kivy.properties import ObjectProperty
from kivy.uix.label import Label
from functools import partial
import datetime
import subprocess


class LoadingAnimation(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_interval(self.update, 1.0 / 60.0)
        self.angle = 0
        self.radius = dp(20)

    def update(self, dt):
        self.angle += 2
        self.canvas.clear()
        with self.canvas:
            Color(0.1333, 0.6863, 1, 1)
            Line(circle=(self.x + self.radius + dp(80),
                         self.center_y,
                         20,
                         0+self.angle,
                         270+self.angle), width=dp(3))

class MainLayout(RelativeLayout):
    pass

class CheckWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_interval(self.test, 1/60)


    def test(self, dt):
        with self.canvas:
            Color(0.06, 0.93, 0.07, 1)
            Line(points=[(self.center_x - dp(30), self.pos[1]+self.height/1.9), (self.center_x-dp(20), self.pos[1]+self.height-dp(50)),
                         (self.center_x + dp(10), self.pos[1]+self.height/1.9 + dp(10))], width=4, cap='round')

class Interface(BoxLayout):
    dism_layout = ObjectProperty(None)
    sfc_layout = ObjectProperty(None)
    chkdsk_layout = ObjectProperty(None)
    start_button = ObjectProperty(None)
    restart_button = ObjectProperty(None)
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        file = open('dates.json', "r", encoding="utf-8")
        data_raw = file.read()
        file.close()
        self.data_dict = json.loads(data_raw)
        Clock.schedule_once(self.set_dates, 1)
        self.dism_label = None
        self.sfc_label = None
        self.chkdsk_label = None

    def set_dates(self, dt):
        pass
        self.dism_layout.clear_widgets()
        self.sfc_layout.clear_widgets()
        self.chkdsk_layout.clear_widgets()
        self.dism_label = Label(text="Never executed" if self.data_dict["dism"]=="" else self.data_dict["dism"])
        self.sfc_label = Label(text="Never executed" if self.data_dict["dism"]=="" else self.data_dict["dism"])
        self.chkdsk_label = Label(text="Never executed" if self.data_dict["dism"]=="" else self.data_dict["dism"])
        self.dism_layout.add_widget(self.dism_label)
        self.sfc_layout.add_widget(self.sfc_label)
        self.chkdsk_layout.add_widget(self.chkdsk_label)


    def run_working_thread(self):
        self.start_button.disabled = True
        thread_test = threading.Thread(target=self.run)
        thread_test.start()

    def run(self):
        Clock.schedule_once(partial(self.clear_widgets_custom, self.dism_layout), 0)
        Clock.schedule_once(partial(self.add_widget_custom, self.dism_layout, LoadingAnimation), 0)
        self.sfc_label.text = "In queue..."
        self.chkdsk_label.text = "In queue..."
        subprocess.run("DISM /Online /Cleanup-image /Restorehealth", shell=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        # os.system("DISM /Online /Cleanup-image /Restorehealth")
        Clock.schedule_once(partial(self.clear_widgets_custom, self.dism_layout), 0)
        Clock.schedule_once(partial(self.add_widget_custom, self.dism_layout, CheckWidget), 0)
        time.sleep(5)

        Clock.schedule_once(partial(self.clear_widgets_custom, self.sfc_layout), 0)
        Clock.schedule_once(partial(self.add_widget_custom, self.sfc_layout, LoadingAnimation), 0)
        subprocess.run("sfc /scannow", shell=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        Clock.schedule_once(partial(self.clear_widgets_custom, self.sfc_layout), 0)
        Clock.schedule_once(partial(self.add_widget_custom, self.sfc_layout, CheckWidget), 0)
        time.sleep(5)

        Clock.schedule_once(partial(self.clear_widgets_custom, self.chkdsk_layout), 0)
        Clock.schedule_once(partial(self.add_widget_custom, self.chkdsk_layout, LoadingAnimation), 0)
        subprocess.run("fsutil dirty set C:", shell=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        Clock.schedule_once(partial(self.clear_widgets_custom, self.chkdsk_layout), 0)
        Clock.schedule_once(partial(self.add_widget_custom, self.chkdsk_layout, LabelReboot), 0)
        Clock.schedule_once(self.show_restart_button, 0)
        date = datetime.datetime.now().date()
        date = date.strftime("%d/%m/%Y")
        dates_dict = {"sfc": date, "dism": date, "chkdsk": date}
        file = open('dates.json', "w", encoding="utf-8")
        file.write(json.dumps(dates_dict))
        file.close()


    def clear_widgets_custom(self, parent, dt):
        parent.clear_widgets()

    def show_restart_button(self, dt):
        self.restart_button.disabled = False
        self.restart_button.opacity = 1

    def add_widget_custom(self, parent, widget, dt):
        parent.add_widget(widget())

    def run_restart_thread(self):
        thread_restart = threading.Thread(target=self.restart_thread)
        thread_restart.start()

    def restart_thread(self):
        os.system("shutdown /r /t 15")

class LabelReboot(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.text = "Required restart"
        self.bold = True
        self.color = (0.92, 0.1, 0.09, 1)


class WindowsMaintenanceApp(App):
    def build(self):
        self.icon = 'logo.png'
        self.title = 'Win Maintenance'


@main_requires_admin
def run_admin():
    WindowsMaintenanceApp().run()

run_admin()