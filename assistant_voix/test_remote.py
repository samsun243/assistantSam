import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core.platform_manager import PlatformManager

try:
    pm = PlatformManager()
    print(f"OS: {pm.os_name}")
    print(f"Screen size: {pm.get_screen_size()}")
    
    import mss
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        sct_img = sct.grab(monitor)
        print(f"MSS Capture successful: {sct_img.size}")
except Exception as e:
    print(f"Error: {e}")
