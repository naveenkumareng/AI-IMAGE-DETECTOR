import urllib.request
import urllib.parse
import json
import mimetypes
import uuid
import os

def post_multipart(url, fields, files):
    boundary = uuid.uuid4().hex
    data = []
    
    for name, value in fields.items():
        data.append(f'--{boundary}')
        data.append(f'Content-Disposition: form-data; name="{name}"')
        data.append('')
        data.append(str(value))
        
    for name, filepath in files.items():
        filename = os.path.basename(filepath)
        mime_type = mimetypes.guess_type(filename)[0] or 'application/octet-stream'
        with open(filepath, 'rb') as f:
            file_content = f.read()
            
        data.append(f'--{boundary}')
        data.append(f'Content-Disposition: form-data; name="{name}"; filename="{filename}"')
        data.append(f'Content-Type: {mime_type}')
        data.append('')
        data.append(file_content.decode('latin1')) # Hack for bytes in string concat logic, better to use bytes throughout but this is quick script
        
    data.append(f'--{boundary}--')
    data.append('')
    
    body = '\r\n'.join(data).encode('latin1')
    headers = {'Content-Type': f'multipart/form-data; boundary={boundary}'}
    
    req = urllib.request.Request(url, data=body, headers=headers, method='POST')
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode('utf-8'))

def test_image(filename, caption, platform):
    print(f"\n--- Testing {filename} ---")
    try:
        if not os.path.exists(filename):
            print(f"File {filename} not found.")
            return

        result = post_multipart(
            'http://localhost:8000/analyze',
            {'platform': platform, 'caption': caption},
            {'file': filename}
        )
        print("Verdict:", result.get('verdict'))
        print("Risk Score:", result.get('verdict_data', {}).get('score'))
        print("Signals:", result.get('signals', {}))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_image("demo_fake.jpg", "Totally real photo", "social")
    test_image("demo_real.jpg", "Breaking news event", "news")
