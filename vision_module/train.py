import os
import torch
from ultralytics import YOLO


def pick_device():
    """Select the best available training device across platforms."""
    if torch.cuda.is_available():
        return "cuda"
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return "mps"
    return "cpu"

def main():
    print("🚦 Smart Traffic Signal Control System: MODEL FINE-TUNING 🚦")
    print("Starting YOLOv8 training on local traffic datastet...\n")
    
    # 1. Load a pre-trained model (starting from nano for speed)
    print("Loading base model: yolov8n.pt")
    model = YOLO("yolov8n.pt")

    # 2. Get dataset configuration path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_config = os.path.join(current_dir, "dataset.yaml")

    # 3. Train the model
    # Note: Adjust epochs, imgsz, and batch size based on your hardware.
    # For a Mac (MPS), 'mps' backend can be specified.
    print(f"\nTraining via dataset configuration: {dataset_config}")
    
    device = pick_device()
    print(f"Using device: {device}")

    results = model.train(
        data=dataset_config,
        epochs=50,                  # Start with 50 epochs
        imgsz=640,                  # Image size
        batch=16,                   # Batch size (reduce if out of memory)
        project="smart_traffic_signal_control_system_models", # Where to save results
        name="custom_traffic_run",  # Experiment name
        device=device,
        patience=10,                # Early stopping
    )

    print("\n✅ Training complete!")
    print(f"Best model weights saved locally at: {results.save_dir}/weights/best.pt")
    print("Replace 'yolov8n.pt' in config.py with your new 'best.pt' to use it.")

if __name__ == "__main__":
    main()
