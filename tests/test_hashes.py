import unittest
import sys
import os
import numpy as np
import cv2

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'python')))
from hasher import ImageHasher

class TestHashEngine(unittest.TestCase):

    def test_phash_return_int(self):

        #Test1: Verify phash return integer
        arr = np.random.randint(0, 256, (100, 100), dtype = np.uint8)
        h = ImageHasher.from_array(arr)
        val = h.phash()
        self.assertIsInstance(val, int)

    def test_dhash_return_int(self):

        #Test2: Verify dhash return integer
        arr = np.random.randint(0, 256, (100, 100), dtype = np.uint8)
        h = ImageHasher.from_array(arr)
        val = h.dhash()
        self.assertIsInstance(val, int)

    def test_identical_images_zero_distance(self):
        
        #Test3: Identical images MUST have a Hamming distance of 0.
        arr = np.random.randint(0, 256, (100, 100), dtype = np.uint8)

        h1 = ImageHasher.from_array(arr)
        h2 = ImageHasher.from_array(arr.copy())

        dist = h1.compare(h2.phash())
        self.assertEqual(dist, 0)

    def test_identical_images_low_distance(self):

        #Test4: Images with minor noise should have low Hamming distance (<15).
        arr = np.random.randint(0, 256, (100, 100), dtype = np.uint8)

        noise = np.random.randint(-5, 6, arr.shape, dtype=np.int16)
        arr_noisy = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)

        h1 = ImageHasher.from_array(arr)
        h2 = ImageHasher.from_array(arr_noisy)

        dist = h1.compare(h2.phash())
        self.assertLess(dist, 15)

    def test_different_images_high_distance(self):

        #Test5: Completely different images can have high Hamming distance. (> 5).
        arr1 = np.indices((100, 100)).sum(axis=0) % 2 * 255
        arr1 = arr1.astype(np.uint8)

        arr2 = np.tile(np.linspace(0, 255, 100), (100, 1)).astype(np.uint8)

        h1 = ImageHasher.from_array(arr1)
        h2 = ImageHasher.from_array(arr2)

        dist = h1.compare(h2.phash())
        print(f"hash1: {h1.phash()}, hash2: {h2.phash()}, dist: {dist}")
        self.assertGreater(dist,5)

if __name__ == '__main__':
    unittest.main()
