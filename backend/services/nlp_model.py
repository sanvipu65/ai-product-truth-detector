from transformers import pipeline
import re
from typing import List, Dict

class NLPProcessor:
    def __init__(self):
        # Initialize sentiment analysis pipeline (using a small, fast model for demo)
        print("Loading sentiment analysis model...")
        self.sentiment_analyzer = pipeline(
            "sentiment-analysis", 
            model="distilbert-base-uncased-finetuned-sst-2-english",
            truncation=True
        )
        
        # Initialize summarization pipeline
        print("Loading summarization model...")
        self.summarizer = pipeline(
            "summarization", 
            model="facebook/bart-large-cnn"
        )

    def is_likely_fake(self, text: str) -> bool:
        """Heuristic-based fake review detection."""
        text = text.strip()
        
        # Rule 1: Too short
        if len(text.split()) < 3:
            return True
            
        # Rule 2: Extremely generic phrases
        generic_phrases = [
            "best product ever", "very nice product", "good product", 
            "awesome", "love it", "amazing", "great value"
        ]
        
        text_lower = text.lower()
        if text_lower in generic_phrases:
            return True
            
        # Rule 3: Repeated characters (e.g. "goooooood")
        if re.search(r'(.)\1{4,}', text_lower):
            return True
            
        return False

    def analyze_reviews(self, reviews: List[Dict]) -> Dict:
        """Process a list of reviews and extract insights."""
        if not reviews:
             return self._empty_result()
             
        real_reviews = []
        fake_count = 0
        total_rating = 0
        rating_count = 0
        
        # 1. Fake Detection & Rating Extraction
        for review in reviews:
            rating = review.get("rating", 0)
            if rating > 0:
                total_rating += rating
                rating_count += 1
                
            text = review.get("text", "")
            if self.is_likely_fake(text):
                fake_count += 1
            else:
                real_reviews.append(text)
                
        average_rating = total_rating / rating_count if rating_count > 0 else 0.0
        total_reviews = len(reviews)
        fake_percentage = (fake_count / total_reviews) * 100 if total_reviews > 0 else 0
        
        if not real_reviews:
            return self._empty_result(fake_percentage)

        # 2. Sentiment Analysis
        # Batch processing is faster for transformers
        # We need to truncate long texts for the sentiment model
        truncated_reviews = [text[:512] for text in real_reviews]
        sentiment_results = self.sentiment_analyzer(truncated_reviews)
        
        pos_count = 0
        neg_count = 0
        
        for result in sentiment_results:
            if result['label'] == 'POSITIVE':
                pos_count += 1
            else:
                neg_count += 1
                
        real_count = len(real_reviews)
        sentiment_dist = {
            "positive": pos_count,
            "negative": neg_count,
            "neutral": 0 # This simple model only outputs POS/NEG. For fine-grained we'd need a different model or thresholds
        }
        
        # 3. Truth Score Calculation
        # Score = ((Real Pos - Real Neg) / Total Real) * 10 - (Fake Penalty)
        # We scale base from -10 to +10, then normalize to 1-10.
        base_score_ratio = (pos_count - neg_count) / real_count
        
        # Map -1.0 -> 1.0 to 1 -> 10
        raw_score = ((base_score_ratio + 1) / 2) * 9 + 1
        
        # Penalize for fake reviews (max 2 points penalty)
        penalty = min(2.0, (fake_percentage / 100) * 4.0)
        
        truth_score = max(1.0, min(10.0, raw_score - penalty))
        
        # 4. Generate Summary & Extract Pros/Cons
        summary_text = ""
        pros = []
        cons = []
        
        # Simple extraction for demo (in production, use zero-shot topic modeling)
        combined_text = " ".join(real_reviews[:10]) 
        
        try:
            if len(combined_text.split()) > 30: # Need enough text somewhat
                # truncate for summarizer max input
                input_text = combined_text[:1024] 
                summary_output = self.summarizer(input_text, max_length=130, min_length=30, do_sample=False)
                summary_text = summary_output[0]['summary_text']
            else:
                summary_text = "Not enough detailed review data to generate a comprehensive AI summary."
        except Exception as e:
            print(f"Summarization error: {e}")
            summary_text = "Could not generate summary from provided text."
            
        # Enhanced heuristic for pros/cons extraction
        # First, gather all candidate sentences
        candidate_sentences = []
        for text in real_reviews:
            sentences = [s.strip() for s in re.split(r'(?<=[.!?]) +', text)]
            for sentence in sentences:
                if 4 < len(sentence.split()) < 40:
                    candidate_sentences.append(sentence)
                    
        # Score candidates using sentiment analyzer to find strong opinions
        if candidate_sentences:
            try:
                 # Limit to first 60 sentences to avoid long processing times in demo
                 scored_sentences = self.sentiment_analyzer(candidate_sentences[:60])
                 for i, result in enumerate(scored_sentences):
                     score = result['score']
                     label = result['label']
                     sentence = candidate_sentences[i]
                     
                     if score > 0.85: # Strong confidence
                         # Some negative-sounding sentences are actually positive (e.g. "without charging")
                         is_actually_positive = any(word in sentence.lower() for word in ["without charging", "no problem", "no issue", "never failed"])
                         
                         if (label == 'POSITIVE' or is_actually_positive) and len(pros) < 10 and sentence not in pros:
                             pros.append(sentence)
                         elif label == 'NEGATIVE' and not is_actually_positive and len(cons) < 10 and sentence not in cons:
                             cons.append(sentence)
            except Exception as e:
                print(f"Sentiment extraction error: {e}")
                
        # Fallback to simple keywords if sentiment analyzer didn't find enough
        if len(pros) < 5 or len(cons) < 5:
             for sentence in candidate_sentences:
                 low_text = sentence.lower()
                 if len(pros) < 10 and any(word in low_text for word in ["good", "great", "awesome", "love", "fantastic", "amazing", "excellent", "best", "recommend", "perfect"]):
                     if sentence not in pros: pros.append(sentence)
                 elif len(cons) < 10 and any(word in low_text for word in ["bad", "poor", "terrible", "hate", "issue", "worst", "broken", "awful", "faulty", "don't buy", "waste"]):
                     if sentence not in cons: cons.append(sentence)

        # 5. Recommendation logic
        if truth_score >= 7.5:
            recommendation = "Worth buying"
        elif truth_score >= 5.0:
            recommendation = "Buy with caution"
        else:
            recommendation = "Not recommended"
            
        return {
            "truth_score": round(truth_score, 1),
            "average_rating": round(average_rating, 1),
            "fake_review_percentage": round(fake_percentage, 1),
            "sentiment_distribution": sentiment_dist,
            "summary": summary_text,
            "pros": pros,
            "cons": cons,
            "recommendation": recommendation
        }
        
    def _empty_result(self, fake_pct=0.0):
        return {
            "truth_score": 0.0,
            "average_rating": 0.0,
            "fake_review_percentage": fake_pct,
            "sentiment_distribution": {"positive": 0, "negative": 0, "neutral": 0},
            "summary": "Not enough data to analyze.",
            "pros": [],
            "cons": [],
            "recommendation": "Not enough data"
        }

# Initialize a global instance so models are loaded once
nlp_processor = NLPProcessor()