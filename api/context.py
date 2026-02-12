from typing import Dict, List

class ContextAnalyzer:
    def __init__(self):
        # Rules for different platforms
        self.platform_rules = {
            "news": {"threshold": 0.3, "strict": True},  # Low tolerance for fakes
            "social": {"threshold": 0.8, "strict": False}, # High tolerance (memes/creative)
            "evidence": {"threshold": 0.1, "strict": True}, # Extremely strict
            "dating": {"threshold": 0.6, "strict": False},
        }
        
        # Suspicious keywords for "Malicious Intent"
        self.suspicious_keywords = [
            "proof", "evidence", "caught", "exposed", "cheat", "scam", 
            "leak", "secret", "real", "truth", "politician", "celeb"
        ]

    def analyze_intent(self, caption: str, platform: str) -> Dict:
        """
        Analyzes the user's intent based on caption and platform context.
        """
        risk_score = 0.0
        flags = []
        
        # 1. Platform Sensitivity
        rules = self.platform_rules.get(platform, {"threshold": 0.5, "strict": False})
        base_modifier = 0.2 if rules["strict"] else 0.0
        
        # 2. Caption Keyword Search (Simple Heuristic)
        caption_lower = caption.lower() if caption else ""
        keyword_hits = [kw for kw in self.suspicious_keywords if kw in caption_lower]
        
        if keyword_hits:
            risk_score += 0.4
            flags.append(f"Suspicious keywords found: {', '.join(keyword_hits)}")
            
        # 3. Sentiment/Urgency (Mock)
        if "!" in caption_lower:
            risk_score += 0.1
            
        return {
            "intent_risk": min(risk_score + base_modifier, 1.0),
            "flags": flags,
            "platform_policy": rules
        }
