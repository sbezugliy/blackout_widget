#!/usr/bin/env python3

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AppIndicator3", "0.1")
from gi.repository import Gtk, GLib, AppIndicator3, Gdk

import requests
from datetime import datetime, timedelta
import subprocess
import os

# ==========================
# CONFIGURATION
# ==========================

POLL_INTERVAL = 300  # seconds
ALERT_BEFORE = 15    # minutes before start

STATE_NORMAL = 0
STATE_ALERT = 1
STATE_NOW = 2
current_state = STATE_NORMAL

# ==========================
# PRECONFIGURED ADDRESS
# ==========================

ADDRESS = "Kyiv, Kyiv, UA"  # preconfigured fixed address
print(f"Using preconfigured address: {ADDRESS}")

# ==========================
# OPENRGB SETUP
# ==========================

try:
    from openrgb import OpenRGBClient
    from openrgb.utils import RGBColor

    rgb_client = OpenRGBClient()
    rgb_client.connect()
    print("OpenRGB connected.")
except Exception as e:
    print(f"OpenRGB not available: {e}")
    rgb_client = None

RGB_NORMAL = RGBColor(144, 238, 144)  # soft lime
RGB_ALERT = RGBColor(255, 0, 0)       # red

# ==========================
# HELPER FUNCTIONS
# ==========================

def fetch_blackouts(address=ADDRESS):
    """
    Fetch blackout schedule from DTEK API.
    Replace this mock with the real API call.
    """
    now = datetime.now()
    return [
        now + timedelta(minutes=10),  # upcoming
        now - timedelta(minutes=2)    # active
    ]

def play_sound():
    subprocess.Popen([
        "paplay",
        "/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga"
    ])

def beep():
    os.system("echo -e '\\a'")

def blink_rgb_red():
    if rgb_client:
        for dev in rgb_client.devices:
            dev.set_color(RGB_ALERT)

def restore_rgb():
    if rgb_client:
        for dev in rgb_client.devices:
            dev.set_color(RGB_NORMAL)

# ==========================
# POPUP WINDOW
# ==========================

popup_window = None  # global window instance

def show_alert_popup(message):
    global popup_window
    if popup_window is None:
        popup_window = Gtk.Window(title="BLACKOUT ALERT")
        popup_window.set_keep_above(True)
        popup_window.set_default_size(400, 200)
        popup_window.override_background_color(Gtk.StateFlags.NORMAL, Gdk.RGBA(1, 0, 0, 1))

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        vbox.set_border_width(20)

        label = Gtk.Label()
        label.set_markup(f"<span font='24' foreground='white'>{message}</span>")
        label.set_justify(Gtk.Justification.CENTER)
        vbox.pack_start(label, True, True, 0)

        button = Gtk.Button(label="Close")
        button.connect("clicked", hide_alert_popup)
        vbox.pack_start(button, False, False, 0)

        popup_window.add(vbox)
        popup_window.show_all()
    else:
        # Update message if already exists
        for child in popup_window.get_children():
            if isinstance(child, Gtk.Box):
                for widget in child.get_children():
                    if isinstance(widget, Gtk.Label):
                        widget.set_markup(f"<span font='24' foreground='white'>{message}</span>")
        popup_window.show_all()

def hide_alert_popup(button=None):
    """Hide the alert popup but keep tray active"""
    global popup_window
    if popup_window:
        popup_window.hide()

# ==========================
# ALERT TRIGGERS
# ==========================

def trigger_alert():

    # New recommended
    indicator.set_icon_full("dialog-warning", "Blackout Alert")
    play_sound()
    beep()
    blink_rgb_red()
    show_alert_popup(f"⚡ Blackout in less than {ALERT_BEFORE} minutes!")

def trigger_now():
    indicator.set_icon("process-stop")  # red tray
    play_sound()
    beep()
    blink_rgb_red()
    show_alert_popup("⚡ BLACKOUT IS ACTIVE NOW!")

# ==========================
# STATE EVALUATION
# ==========================

def evaluate_state():
    global current_state

    now = datetime.now()
    blackouts = fetch_blackouts(ADDRESS)

    for start in blackouts:
        delta = start - now

        # Active blackout
        if timedelta(minutes=-6) <= delta <= timedelta(minutes=0):
            if current_state != STATE_NOW:
                current_state = STATE_NOW
                trigger_now()
            return True

        # Upcoming blackout
        if timedelta(minutes=0) <= delta <= timedelta(minutes=ALERT_BEFORE):
            if current_state != STATE_ALERT:
                current_state = STATE_ALERT
                trigger_alert()
            return True

    # Normal state
    if current_state != STATE_NORMAL:
        current_state = STATE_NORMAL
        indicator.set_icon("media-playback-start")  # green tray
        restore_rgb()
        hide_alert_popup()

    return True

# ==========================
# TRAY SETUP
# ==========================

indicator = AppIndicator3.Indicator.new(
    "blackout-indicator",
    "media-playback-start",
    AppIndicator3.IndicatorCategory.APPLICATION_STATUS
)
indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)

menu = Gtk.Menu()
quit_item = Gtk.MenuItem(label="Quit")
quit_item.connect("activate", Gtk.main_quit)
menu.append(quit_item)
menu.show_all()
indicator.set_menu(menu)

# ==========================
# MAIN LOOP
# ==========================

GLib.timeout_add_seconds(POLL_INTERVAL, evaluate_state)
evaluate_state()
Gtk.main()
