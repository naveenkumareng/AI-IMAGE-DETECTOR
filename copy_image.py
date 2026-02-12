import shutil
import os

source = r"C:/Users/ASUS/.gemini/antigravity/brain/tempmediaStorage/media__1770879336163.png"
destination = r"d:/MEDIA/AI IMAGE DETECTION/truthlens/static/noir_bg.png"

try:
    if os.path.exists(source):
        shutil.copy2(source, destination)
        print(f"Successfully copied to {destination}")
    else:
        print(f"Source file not found: {source}")
except Exception as e:
    print(f"Error copying file: {e}")
