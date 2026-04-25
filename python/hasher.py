import cv2
import numpy as np
import verifai_engine as ve

class ImageHasher:
    def __init__(self, image_path):
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise FileNotFoundError(f"Could not read the image at {image_path}.")
        #OpenCv shape for row, col == height, width
        self.height, self.width = img.shape
        #Flatten and cast to float32 pointer for zero-copy C++ processing
        self.pixels = img.flatten().astype(np.float32)

    @classmethod
    def from_array(cls, img_array):
        instance = cls.__new__(cls)
        instance.height, instance.width = img_array.shape
        instance.pixels = img_array.flatten().astype(np.float32)
        return instance

    def phash(self):
        return ve.compute_phash(self.pixels, self.width, self.height)
    def dhash(self):
        return ve.compute_dhash(self.pixels, self.width, self.height)
    
    def compare(self, other):
        my_hash = self.phash()
        other_hash = other.phash() if isinstance(other, ImageHasher) else other
        return ve.hamming_dist(my_hash, other_hash)

class VideoHasher:
    def __init__(self, vid_path):
        self.vid_path = vid_path
        cap = cv2.VideoCapture(vid_path)
        if not cap.isOpened():
            raise FileNotFoundError(f"Could not read the video at {vid_path}.")
        cap.release()

    
    def sample_frame(self, target_fps=1):

        cap = cv2.VideoCapture(self.vid_path)
        
        actual_fps = cap.get(cv2.CAP_PROP_FPS)
        if actual_fps <= 0:
            actual_fps = 30.0 
            
        frame_interval = max(1, int(actual_fps / target_fps))

        frame_count = 0
        seq_hashes = []

        while True:
            success, frame = cap.read()
            if not success:
                break #End of video

            if frame_count % frame_interval == 0:
                #Convert to grayscale in memory
                gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                #using factory method (Zero I/O) to avoid extra copy
                frame_hasher = ImageHasher.from_array(gray_frame)
                #hash computation and appending with timestamp
                timestamp_sec = frame_count / actual_fps
                seq_hashes.append({
                    "timestamp": round(timestamp_sec, 2),
                    "phash": frame_hasher.phash()
                })
            frame_count += 1
        
        cap.release()
        return seq_hashes