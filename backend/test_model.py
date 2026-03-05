# test_model.py
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os

print("=== TESTING MODEL LOAD ===")

model_path = os.path.join("..", "models", "my_custom_bullying_model")

print(f"Looking for model at: {model_path}")
print(f"Exists: {os.path.exists(model_path)}")

if os.path.exists(model_path):
    print("\nTrying to load model...")
    try:
        model = AutoModelForSequenceClassification.from_pretrained(model_path)
        tokenizer = AutoTokenizer.from_pretrained(model_path)
        print("✅ Model loaded successfully!")
        
        # Test prediction
        test_text = "You are stupid"
        inputs = tokenizer(test_text, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
        
        predicted_class = torch.argmax(predictions).item()
        confidence = predictions[0][predicted_class].item()
        
        print(f"\n🧪 Test prediction:")
        print(f"Text: '{test_text}'")
        print(f"Prediction: {'Bullying' if predicted_class == 1 else 'Not Bullying'}")
        print(f"Confidence: {confidence*100:.1f}%")
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        print(f"Error type: {type(e).__name__}")
        
else:
    print("❌ Model folder not found!")
    print("Make sure you have: models/my_custom_bullying_model/ with:")
    print("  - config.json")
    print("  - pytorch_model.bin")
    print("  - tokenizer files")