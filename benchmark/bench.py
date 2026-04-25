import cv2
import time
import numpy as np
import sys
import os


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'python')))
import verifai_engine as ve

def run_benchmark(image_path, iterations:1000):
    print(f"Loading Image: {image_path}")
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"Erorr: Could not read image {image_path}. Put a valid image in the folder")
        return
    
    h, w = img.shape
    
    print("Flattering image buffer...")
    pixels = img.flatten().astype(np.float32)

    print(f"Running pHash hot-path benchmark ({iterations} Iterations)...")

    _ = ve.compute_phash(pixels, w, h)

    start_time = time.perf_counter()

    for _ in range(iterations):
        _ = ve.compute_phash(pixels, w, h)

    end_time = time.perf_counter()

    total_time = end_time - start_time
    time_per_image = total_time / iterations
    fps = 1.0/time_per_image

    print("-" * 40)
    print(f"Total time for {iterations} passes : {total_time:.4f} sec")
    print(f"Latency per frame             : {time_per_image * 1000:.4f} ms")
    print(f"Raw Throughput (Single Core)  : {fps:.2f} FPS")
    print("-" * 40)


if __name__ == "__main__":
    run_benchmark("test_sports.jpg", iterations=100)