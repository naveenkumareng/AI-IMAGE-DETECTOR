from PIL import Image
import random
import time

class AIImageDetector:
    def __init__(self):
        print("Loading AI Detection Model (Mock)...")
        # In a real implementation, load ResNet/EfficientNet here:
        # self.model = torch.load("models/resnet_finetuned.pth")
        pass

    def predict(self, image: Image.Image):
        """
        Predicts whether an image is AI-generated.
        Returns a probability (0.0 = Real, 1.0 = Fake).
        """
        # SIMULATION LOGIC FOR DEMO:
        # We can't easily run a 100MB+ model in this environment instantly without downloading it.
        # So we'll use a heuristic to make the demo "feel" real.
        
        # 1. Check for specific image sizes common to AI generators (e.g., 1024x1024)
        w, h = image.size
        is_square = w == h
        is_standard_ai_res = (w == 1024 and h == 1024) or (w == 512 and h == 512)
        
        # Base probability (Balanced Mode)
        prob = 0.35
        
        if is_standard_ai_res:
            prob += 0.4  # Strong indicator for raw AI outputs
            
        # Add slight random variance (reduced)
        prob += random.uniform(0.0, 0.1)
        
        # Clamp
        return max(0.0, min(0.98, prob))

# Initialize singleton
detector = AIImageDetector()
