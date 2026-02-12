from PIL import Image, ImageDraw
import random
import os

def create_image(filename, width, height, smooth=False):
    img = Image.new('RGB', (width, height), color='white')
    pixels = img.load()
    
    # Simple noise generation
    for i in range(width):
        for j in range(height):
            if smooth:
                # Simulating smooth gradients (often seen in AI)
                r = int((i/width) * 255)
                g = int((j/height) * 255)
                b = 100
            else:
                # Random noise (Real photo-like noise)
                r = random.randint(0, 255)
                g = random.randint(0, 255)
                b = random.randint(0, 255)
            pixels[i, j] = (r, g, b)
            
    img.save(filename)
    print(f"Created {filename} ({width}x{height})")

if __name__ == "__main__":
    # 1. Simulate AI Image (1024x1024, smooth)
    create_image("test_fake.jpg", 1024, 1024, smooth=True)
    
    # 2. Simulate Real Image (800x600, noisy)
    create_image("test_real.jpg", 800, 600, smooth=False)
