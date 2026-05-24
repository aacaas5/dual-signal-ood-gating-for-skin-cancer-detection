# Model utilities for Skin Cancer OOD Detection

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from PIL import Image
from torchvision import transforms, models
from transformers import ViTImageProcessor, ViTModel
import json
import os

class SkinCancerOODDetector:
    """Combined OOD Detection: ViT + Energy with ReAct"""
    
    def __init__(self, config):
        self.config = config
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Using device: {self.device}")
        
        # Image transforms
        self.transform = transforms.Compose([
            transforms.Resize((config.IMAGE_SIZE, config.IMAGE_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(config.IMAGENET_MEAN, config.IMAGENET_STD)
        ])
        
        # Load models
        self._load_resnet()
        self._load_vit()
        self._load_thresholds()
        
    def _load_resnet(self):
        """Load trained ResNet50 classifier"""
        print("Loading ResNet50...")
        
        # Create model architecture
        self.resnet = models.resnet50(weights=None)
        self.resnet.fc = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(self.resnet.fc.in_features, self.config.NUM_CLASSES)
        )
        
        # Load weights if available
        if os.path.exists(self.config.RESNET_MODEL_PATH):
            state_dict = torch.load(self.config.RESNET_MODEL_PATH, map_location=self.device)
            self.resnet.load_state_dict(state_dict)
            print(f"Loaded ResNet50 weights from {self.config.RESNET_MODEL_PATH}")
        else:
            print("Warning: No trained ResNet50 weights found. Using random initialization.")
        
        self.resnet = self.resnet.to(self.device)
        self.resnet.eval()
        
        # Feature extractor (without FC layer)
        self.resnet_feat = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
        self.resnet_feat.fc = nn.Identity()
        
        # Copy backbone weights from trained model
        for name, param in self.resnet.named_parameters():
            if 'fc' not in name:
                self.resnet_feat.state_dict()[name].copy_(param)
        
        self.resnet_feat = self.resnet_feat.to(self.device)
        self.resnet_feat.eval()
        
        # Get FC layer for energy computation
        self.fc_layer = self.resnet.fc.to(self.device)
        self.fc_layer.eval()
        
    def _load_vit(self):
        """Load ViT model for embeddings"""
        print("Loading ViT...")
        self.vit_processor = ViTImageProcessor.from_pretrained('google/vit-base-patch16-224')
        self.vit = ViTModel.from_pretrained('google/vit-base-patch16-224').to(self.device)
        self.vit.eval()
        
        # Load ViT center if available
        if os.path.exists(self.config.VIT_CENTER_PATH):
            self.vit_center = np.load(self.config.VIT_CENTER_PATH)
            print(f"Loaded ViT center from {self.config.VIT_CENTER_PATH}")
        else:
            # Default center (zeros) - should be computed from training data
            self.vit_center = np.zeros(768)
            print("Warning: No ViT center found. Using zeros.")
    
    def _load_thresholds(self):
        """Load OOD detection thresholds"""
        if os.path.exists(self.config.THRESHOLDS_PATH):
            with open(self.config.THRESHOLDS_PATH, 'r') as f:
                thresholds = json.load(f)
            self.vit_threshold = thresholds.get('vit_threshold', 50.0)
            self.energy_threshold = thresholds.get('energy_threshold', -5.0)
            self.react_threshold = thresholds.get('react_threshold', 1.0)
            print(f"Loaded thresholds from {self.config.THRESHOLDS_PATH}")
        else:
            # Default thresholds - should be computed from training data
            self.vit_threshold = 50.0
            self.energy_threshold = -5.0
            self.react_threshold = 1.0
            print("Warning: No thresholds found. Using defaults.")
    
    def extract_vit_embedding(self, img):
        """Extract ViT CLS token embedding"""
        inputs = self.vit_processor(images=img, return_tensors="pt")
        pixel_values = inputs['pixel_values'].to(self.device)
        
        with torch.no_grad():
            outputs = self.vit(pixel_values=pixel_values)
            embedding = outputs.last_hidden_state[:, 0, :].cpu().numpy()[0]
        
        return embedding
    
    def compute_energy_with_react(self, features):
        """Compute Energy score with ReAct clipping"""
        # Apply ReAct clipping
        features_clipped = np.clip(features, None, self.react_threshold)
        features_tensor = torch.FloatTensor(features_clipped).unsqueeze(0).to(self.device)
        
        # Get logits from FC layer
        with torch.no_grad():
            logits = self.fc_layer(features_tensor)
        
        # Compute energy score: -logsumexp(logits)
        energy = -torch.logsumexp(logits, dim=1).item()
        return energy
    
    def predict(self, image_path):
        """
        Main prediction function
        Returns: dict with classification, OOD scores, and decision
        """
        # Load image
        img = Image.open(image_path).convert('RGB')
        img_tensor = self.transform(img).unsqueeze(0).to(self.device)
        
        # 1. Classification with ResNet50
        with torch.no_grad():
            outputs = self.resnet(img_tensor)
            probabilities = F.softmax(outputs, dim=1)[0].cpu().numpy()
            predicted_class = int(outputs.argmax(dim=1).item())
            confidence = float(probabilities[predicted_class])
        
        # 2. Extract ResNet features for Energy score
        with torch.no_grad():
            resnet_features = self.resnet_feat(img_tensor).cpu().numpy()[0]
        
        # 3. Compute Energy score with ReAct
        energy_score = self.compute_energy_with_react(resnet_features)
        
        # 4. Extract ViT embedding and compute distance
        vit_embedding = self.extract_vit_embedding(img)
        vit_distance = float(np.linalg.norm(vit_embedding - self.vit_center))
        
        # 5. OOD Decision (Combined Gate)
        vit_pass = vit_distance <= self.vit_threshold
        energy_pass = energy_score <= self.energy_threshold
        is_in_distribution = vit_pass and energy_pass
        
        # Prepare result
        result = {
            'is_in_distribution': is_in_distribution,
            'predicted_class': self.config.CLASS_NAMES[predicted_class],
            'predicted_class_idx': predicted_class,
            'confidence': confidence,
            'probabilities': {
                name: float(prob) for name, prob in zip(self.config.CLASS_NAMES, probabilities)
            },
            'ood_scores': {
                'vit_distance': vit_distance,
                'vit_threshold': self.vit_threshold,
                'vit_pass': vit_pass,
                'energy_score': energy_score,
                'energy_threshold': self.energy_threshold,
                'energy_pass': energy_pass
            },
            'decision': 'IN-DISTRIBUTION (Valid Skin Lesion)' if is_in_distribution else 'OUT-OF-DISTRIBUTION (Not a valid skin lesion image)'
        }
        
        return result


def save_model_artifacts(resnet_model, vit_center, thresholds, config):
    """Save all model artifacts for deployment"""
    os.makedirs(config.MODEL_DIR, exist_ok=True)
    
    # Save ResNet50 weights
    torch.save(resnet_model.state_dict(), config.RESNET_MODEL_PATH)
    print(f"Saved ResNet50 to {config.RESNET_MODEL_PATH}")
    
    # Save ViT center
    np.save(config.VIT_CENTER_PATH, vit_center)
    print(f"Saved ViT center to {config.VIT_CENTER_PATH}")
    
    # Save thresholds
    with open(config.THRESHOLDS_PATH, 'w') as f:
        json.dump(thresholds, f, indent=2)
    print(f"Saved thresholds to {config.THRESHOLDS_PATH}")
