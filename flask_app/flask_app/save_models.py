# Script to save model artifacts from notebook for Flask deployment
# Run this in your notebook after training

import torch
import numpy as np
import json
import os

def save_for_flask_deployment(resnet_model, vit_center, vit_threshold, 
                               energy_threshold, react_threshold,
                               output_dir='flask_app/models'):
    """
    Save all model artifacts for Flask deployment
    
    Parameters:
    -----------
    resnet_model : torch.nn.Module
        Trained ResNet50 model
    vit_center : np.ndarray
        Center of ViT embeddings from training data
    vit_threshold : float
        ViT distance threshold (e.g., 90th percentile)
    energy_threshold : float
        Energy score threshold (e.g., 95th percentile)
    react_threshold : float
        ReAct clipping threshold (e.g., 90th percentile of features)
    output_dir : str
        Directory to save model artifacts
    """
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Save ResNet50 model weights
    resnet_path = os.path.join(output_dir, 'resnet50_skin_cancer.pth')
    torch.save(resnet_model.state_dict(), resnet_path)
    print(f"✅ Saved ResNet50 weights to: {resnet_path}")
    
    # 2. Save ViT center
    vit_center_path = os.path.join(output_dir, 'vit_center.npy')
    np.save(vit_center_path, vit_center)
    print(f"✅ Saved ViT center to: {vit_center_path}")
    
    # 3. Save thresholds
    thresholds = {
        'vit_threshold': float(vit_threshold),
        'energy_threshold': float(energy_threshold),
        'react_threshold': float(react_threshold)
    }
    thresholds_path = os.path.join(output_dir, 'thresholds.json')
    with open(thresholds_path, 'w') as f:
        json.dump(thresholds, f, indent=2)
    print(f"✅ Saved thresholds to: {thresholds_path}")
    
    print("\n" + "="*60)
    print("MODEL ARTIFACTS SAVED SUCCESSFULLY!")
    print("="*60)
    print(f"Output directory: {output_dir}")
    print(f"\nFiles created:")
    print(f"  - resnet50_skin_cancer.pth (model weights)")
    print(f"  - vit_center.npy (ViT embedding center)")
    print(f"  - thresholds.json (OOD thresholds)")
    print("\nYou can now run the Flask app with: python app.py")
    

# Example usage in notebook:
"""
# After training, run this cell to save models for Flask:

save_for_flask_deployment(
    resnet_model=resnet,           # Your trained ResNet50
    vit_center=vit_center,         # ViT embedding center from training
    vit_threshold=vit_threshold,   # ViT distance threshold
    energy_threshold=energy_threshold_react,  # Energy threshold
    react_threshold=react_threshold,  # ReAct clipping threshold
    output_dir='flask_app/models'
)
"""
