# Blackout Widget

A lightweight Ubuntu widget that alerts you about scheduled or active power blackouts.

Features:

- Persistent red popup alerts for active blackouts
- Pre-alert notifications 15 minutes before a blackout
- Tray icon showing current status: green (normal), yellow (alert), red (now)
- Audio alerts (`paplay` + system beep)
- iRGB device integration using OpenRGB:
  - Blinks red during alerts
  - Restores devices to soft lime (144,238,144) after alert
- Configurable polling interval (default 5 min)

...

## Author

Sergey Bezugliy