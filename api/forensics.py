from PIL import Image, ImageChops, ImageEnhance
import numpy as np
import io

def perform_ela(image: Image.Image, quality: int = 90) -> Image.Image:
    """
    Performs Error Level Analysis (ELA) on the input image.
    Saves the image at a specific quality level, then finds the difference
    between the original and the compressed version.
    """
    # 1. Save the original to a buffer at specific quality
    buffer = io.BytesIO()
    image.convert('RGB').save(buffer, 'JPEG', quality=quality)
    buffer.seek(0)
    
    # 2. Load the compressed image
    compressed_image = Image.open(buffer)
    
    # 3. Calculate the difference (absolute difference)
    ela_image = ImageChops.difference(image.convert('RGB'), compressed_image)
    
    # 4. Enhance the brightness of the difference to make it visible
    # Finding the maximum value in the difference image to scale it
    extrema = ela_image.getextrema()
    max_diff = max([ex[1] for ex in extrema])
    
    if max_diff == 0:
        max_diff = 1
        
    scale = 255.0 / max_diff
    ela_image = ImageEnhance.Brightness(ela_image).enhance(scale)
    
    return ela_image

def analyze_noise(image: Image.Image) -> float:
    """
    Simple noise analysis to detect potential smoothing (common in some AI generators).
    Returns a 'noise_score' (higher = more noise/texture, lower = smoother).
    """
    # Convert to grayscale
    gray = image.convert('L')
    # Calculate standard deviation of pixel values (very rough proxy for texture)
    # A real implementation would use local variance or wavelet transform
    stat = np.std(np.array(gray))
    return float(stat)
