#!/usr/bin/env python3

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AppIndicator3", "0.1")

from gi.repository import Gtk, GLib, AppIndicator3

import requests
from datetime import datetime, timedelta
import subprocess
import os

# ==========================
# CONFIG
# ==========================

POLL_INTERVAL = 300  # seconds
ALERT_BEFORE = 15    # minutes before start

STATE_NORMAL = 0
STATE_ALERT = 1
STATE_NOW = 2

current_state = STATE_NORMAL


# ==========================
# MOCK FETCH FUNCTION
# Replace with real API
# ==========================

def fetch_blackouts():
    now = datetime.now()
    return [
        now + timedelta(minutes=10),  # upcoming
        now - timedelta(minutes=2)    # active
    ]


# ==========================
# ALERT ACTIONS
# ==========================

def play_sound():
    subprocess.Popen(["paplay",
                      "/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga"])


def beep():
    os.system("echo -e '\\a'")


def blink_rgb_red():
    # Requires OpenRGB installed
    subprocess.Popen([
        "openrgb", "--mode", "static",
        "--color", "FF0000"
    ])


def restore_rgb():
    subprocess.Popen([
        "openrgb", "--mode", "static",
        "--color", "00FF00"
    ])


def show_popup(message):
    dialog = Gtk.MessageDialog(
        None,
        0,
        Gtk.MessageType.WARNING,
        Gtk.ButtonsType.CLOSE,
        message,
    )
    dialog.set_keep_above(True)
    dialog.run()
    dialog.destroy()


# ==========================
# STATE CHECK LOGIC
# ==========================

def evaluate_state():
    global current_state

    now = datetime.now()
    blackouts = fetch_blackouts()

    for start in blackouts:
        delta = start - now

        if delta <= timedelta(minutes=0) and delta >= timedelta(hours=-6):
            if current_state != STATE_NOW:
                current_state = STATE_NOW
                print("NOW")
                trigger_now()
            return True

        if timedelta(minutes=0) <= delta <= timedelta(minutes=ALERT_BEFORE):
            if current_state != STATE_ALERT:
                current_state = STATE_ALERT
                trigger_alert()
            return True

    if current_state != STATE_NORMAL:
        current_state = STATE_NORMAL
        restore_rgb()
        indicator.set_icon("media-playback-start")  # green icon

    return True


# ==========================
# ALERT TRIGGERS
# ==========================

def trigger_alert():
    indicator.set_icon("dialog-warning")
    play_sound()
    beep()
    blink_rgb_red()
    show_popup("⚡ Blackout in less than 15 minutes!")


def trigger_now():
    indicator.set_icon("process-stop")
    play_sound()
    beep()
    blink_rgb_red()
    show_popup("⚡ BLACKOUT IS ACTIVE NOW!")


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
