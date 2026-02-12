
import urllib.request
import urllib.parse
import json
import mimetypes
import uuid
import os
from create_test_images import create_image

# Configuration
API_URL = "http://localhost:8000/analyze"

def upload_image(image_path, platform="web"):
    """
    Uploads an image to the API using multipart/form-data.
    Uses only standard library (urllib) to avoid dependencies.
    """
    boundary = uuid.uuid4().hex
    headers = {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "User-Agent": "TruthLens-Demo-Script"
    }

    # Prepare the body
    body = []
    
    # helper to append fields
    def add_field(name, value):
        body.append(f"--{boundary}".encode("utf-8"))
        body.append(f'Content-Disposition: form-data; name="{name}"'.encode("utf-8"))
        body.append(b"")
        body.append(str(value).encode("utf-8"))

    # helper to append file
    def add_file(name, filename, file_path):
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = "application/octet-stream"
        
        with open(file_path, "rb") as f:
            file_content = f.read()

        body.append(f"--{boundary}".encode("utf-8"))
        body.append(f'Content-Disposition: form-data; name="{name}"; filename="{filename}"'.encode("utf-8"))
        body.append(f"Content-Type: {mime_type}".encode("utf-8"))
        body.append(b"")
        body.append(file_content)

    # Add form fields
    add_field("platform", platform)
    add_file("file", os.path.basename(image_path), image_path)
    
    # Close boundary
    body.append(f"--{boundary}--".encode("utf-8"))
    body.append(b"")
    
    payload = b"\r\n".join(body)

    try:
        req = urllib.request.Request(API_URL, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result
    except urllib.error.URLError as e:
        print(f"Error connecting to API: {e}")
        if hasattr(e, 'read'):
             print(e.read().decode('utf-8'))
        return None

def print_result(title, result):
    print(f"\n--- {title} ---")
    if result:
        print(f"Verdict: {result['verdict']}")
        print(f"Risk Score: {result['verdict_data']['score']:.2f}")
        print(f"ML Probability (Fake): {result['signals']['ml_probability']:.2f}")
        print(f"Details: {result['verdict_data']['desc']}")
    else:
        print("Analysis Failed.")

if __name__ == "__main__":
    print("Generating Test Images...")
    
    # 1. Create a "Fake" Image (Smooth, AI-like resolution)
    fake_img = "demo_fake.jpg"
    create_image(fake_img, 1024, 1024, smooth=True)
    
    # 2. Create a "Real" Image (Noisy, Random resolution)
    real_img = "demo_real.jpg"
    create_image(real_img, 800, 600, smooth=False)
    
    print("\nRunning Detection Demo...")
    
    # Test Fake
    print(f"Testing {fake_img} (Should be detected as AI/Suspicious)...")
    res_fake = upload_image(fake_img)
    print_result("FAKE IMAGE ANALYSIS", res_fake)
    
    # Test Real
    print(f"\nTesting {real_img} (Should be Safe)...")
    res_real = upload_image(real_img)
    print_result("REAL IMAGE ANALYSIS", res_real)
    
    print("\nDemo Complete.")
