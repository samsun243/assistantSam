import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib
import os
import subprocess
import requests
import threading
import time

class SamHUD(Gtk.Window):
    def __init__(self):
        super().__init__(title="Sam HUD")
        self.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self.set_keep_above(True)
        self.set_decorated(False)
        self.set_app_paintable(True)
        self.set_skip_taskbar_hint(True)
        
        # Support transparency
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual and screen.is_composited():
            self.set_visual(visual)

        # State
        self.is_listening = False
        self.pulse_size = 0
        self.pulse_direction = 1
        
        # Drawing area for the "Orb"
        self.area = Gtk.DrawingArea()
        self.area.set_size_request(200, 200)
        self.area.connect("draw", self.on_draw)
        self.add(self.area)

        # Events for dragging
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.BUTTON_MOTION_MASK)
        self.connect("button-press-event", self.on_button_press)
        self.connect("button-release-event", self.on_button_release)
        self.connect("motion-notify-event", self.on_motion_notify)
        
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.is_dragging = False
        self.click_time = 0

        # CSS Styling
        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(b"""
            window { background-color: rgba(0, 0, 0, 0); }
        """)
        Gtk.StyleContext.add_provider_for_screen(screen, css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        self.show_all()
        self.move(100, 100) # Top left
        
        # Animation and Polling
        GLib.timeout_add(50, self.update_animation)
        GLib.timeout_add(2000, self.poll_status) # Every 2 seconds

    def update_animation(self):
        if self.is_listening:
            self.pulse_size += 2 * self.pulse_direction
            if self.pulse_size > 20 or self.pulse_size < 0:
                self.pulse_direction *= -1
        else:
            self.pulse_size = 0
        self.queue_draw()
        return True

    def poll_status(self):
        def _poll():
            try:
                r = requests.get("http://localhost:5000/api/voice/status", timeout=1)
                if r.status_code == 200:
                    data = r.json()
                    self.is_listening = data.get('listening', False)
            except:
                pass
        threading.Thread(target=_poll, daemon=True).start()
        return True

    def on_draw(self, widget, cr):
        # Draw a beautiful glowing orb
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(0) # Clear
        cr.paint()
        cr.set_operator(2) # Over

        import cairo
        center_x, center_y = 100, 100
        
        # Listening Pulse Effect
        if self.is_listening:
            cr.set_source_rgba(0.22, 0.74, 0.97, 0.3)
            cr.arc(center_x, center_y, 80 + self.pulse_size, 0, 2 * 3.14159)
            cr.fill()

        # Outer Glow
        pattern = cairo.RadialGradient(center_x, center_y, 10, center_x, center_y, 90)
        if self.is_listening:
            pattern.add_color_stop_rgba(0, 1, 0.2, 0.2, 0.9) # Red when active
        else:
            pattern.add_color_stop_rgba(0, 0.22, 0.74, 0.97, 0.9) # #38bdf8
            
        pattern.add_color_stop_rgba(0.5, 0.22, 0.74, 0.97, 0.4)
        pattern.add_color_stop_rgba(1, 0.22, 0.74, 0.97, 0)
        cr.set_source(pattern)
        cr.arc(center_x, center_y, 90, 0, 2 * 3.14159)
        cr.fill()

        # Inner Circle
        if self.is_listening:
            cr.set_source_rgba(1, 0.2, 0.2, 0.9)
        else:
            cr.set_source_rgba(0.22, 0.74, 0.97, 0.8)
        cr.arc(center_x, center_y, 35, 0, 2 * 3.14159)
        cr.fill()
        
        # Add a "S" or icon in middle? 
        cr.set_source_rgba(1, 1, 1, 0.5)
        cr.set_line_width(2)
        cr.arc(center_x, center_y, 15, 0, 2 * 3.14159)
        cr.stroke()

    def toggle_voice(self):
        def _toggle():
            try:
                endpoint = "stop" if self.is_listening else "start"
                requests.post(f"http://localhost:5000/api/voice/{endpoint}", timeout=2)
                # Force immediate poll
                self.poll_status()
            except Exception as e:
                print(f"Error toggling voice: {e}")
        threading.Thread(target=_toggle, daemon=True).start()

    def on_button_press(self, widget, event):
        if event.button == 1: # Left Click
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            self.is_dragging = True
            self.click_time = event.time
        
        elif event.button == 3: # Right Click
            # Open Dashboard
            subprocess.Popen(["xdg-open", "http://localhost:5000"])

    def on_button_release(self, widget, event):
        if event.button == 1:
            self.is_dragging = False
            # If it was a quick click (less than 200ms)
            if event.time - self.click_time < 200:
                self.toggle_voice()

    def on_motion_notify(self, widget, event):
        if self.is_dragging:
            win_x, win_y = self.get_position()
            self.move(int(win_x + (event.x - self.drag_start_x)), int(win_y + (event.y - self.drag_start_y)))

if __name__ == "__main__":
    win = SamHUD()
    Gtk.main()
