"""
Visual Regression Module for screen comparison.
Uses image hashing and structural similarity to detect screen changes.
"""
import hashlib
from typing import Tuple, Optional
from PIL import Image
import numpy as np

try:
    from skimage.metrics import structural_similarity as ssim
    SKIMAGE_AVAILABLE = True
except ImportError:
    SKIMAGE_AVAILABLE = False
    print("Warning: scikit-image not available. Using simpler comparison methods.")


class VisualRegression:
    """
    Handles visual regression testing and screen comparison.
    Uses perceptual hashing and structural similarity to detect changes.
    """
    
    def __init__(self, similarity_threshold: float = 0.95):
        """
        Initialize visual regression.
        
        Args:
            similarity_threshold: Minimum similarity to consider screens identical (0-1)
        """
        self.similarity_threshold = similarity_threshold
    
    def compute_image_hash(self, image: Image.Image) -> str:
        """
        Compute a perceptual hash of an image.
        Uses average hash (aHash) algorithm.
        
        Args:
            image: PIL Image object
        
        Returns:
            Hexadecimal hash string
        """
        # Convert to grayscale and resize to 8x8 for faster hashing
        image = image.convert('L').resize((8, 8), Image.Resampling.LANCZOS)
        
        # Calculate average pixel value
        pixels = np.array(image)
        avg = pixels.mean()
        
        # Create hash based on pixels above/below average
        hash_bits = []
        for row in pixels:
            for pixel in row:
                hash_bits.append('1' if pixel > avg else '0')
        
        # Convert to hex
        hash_string = ''.join(hash_bits)
        hash_hex = hex(int(hash_string, 2))[2:]
        
        return hash_hex
    
    def compute_phash(self, image: Image.Image) -> str:
        """
        Compute perceptual hash using difference hash (dHash).
        More robust than average hash.
        
        Args:
            image: PIL Image object
        
        Returns:
            Hexadecimal hash string
        """
        # Convert to grayscale and resize to 9x8
        image = image.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
        pixels = np.array(image)
        
        # Compute differences between adjacent pixels
        hash_bits = []
        for row in pixels:
            for i in range(len(row) - 1):
                hash_bits.append('1' if row[i] < row[i + 1] else '0')
        
        # Convert to hex
        hash_string = ''.join(hash_bits)
        hash_hex = hex(int(hash_string, 2))[2:]
        
        return hash_hex
    
    def compute_md5_hash(self, image: Image.Image) -> str:
        """
        Compute MD5 hash of image bytes.
        Fast but sensitive to any changes.
        
        Args:
            image: PIL Image object
        
        Returns:
            MD5 hash string
        """
        image_bytes = image.tobytes()
        return hashlib.md5(image_bytes).hexdigest()
    
    def compute_similarity(
        self,
        image1: Image.Image,
        image2: Image.Image,
        method: str = "ssim"
    ) -> float:
        """
        Compute similarity between two images.
        
        Args:
            image1: First PIL Image
            image2: Second PIL Image
            method: Method to use ('ssim', 'phash', 'ahash')
        
        Returns:
            Similarity score (0-1), where 1 is identical
        """
        # Ensure same size
        if image1.size != image2.size:
            image2 = image2.resize(image1.size, Image.Resampling.LANCZOS)
        
        if method == "ssim" and SKIMAGE_AVAILABLE:
            return self._compute_ssim(image1, image2)
        elif method == "phash":
            return self._compute_phash_similarity(image1, image2)
        elif method == "ahash":
            return self._compute_ahash_similarity(image1, image2)
        else:
            # Fallback to simple pixel comparison
            return self._compute_pixel_similarity(image1, image2)
    
    def _compute_ssim(self, image1: Image.Image, image2: Image.Image) -> float:
        """Compute Structural Similarity Index (SSIM)."""
        # Convert to grayscale numpy arrays
        img1_array = np.array(image1.convert('L'))
        img2_array = np.array(image2.convert('L'))
        
        # Compute SSIM
        similarity = ssim(img1_array, img2_array, data_range=255)
        return float(similarity)
    
    def _compute_phash_similarity(self, image1: Image.Image, image2: Image.Image) -> float:
        """Compute similarity using perceptual hash."""
        hash1 = self.compute_phash(image1)
        hash2 = self.compute_phash(image2)
        
        # Hamming distance
        distance = self._hamming_distance(hash1, hash2)
        max_distance = len(hash1) * 4  # Each hex char represents 4 bits
        
        similarity = 1.0 - (distance / max_distance)
        return max(0.0, min(1.0, similarity))
    
    def _compute_ahash_similarity(self, image1: Image.Image, image2: Image.Image) -> float:
        """Compute similarity using average hash."""
        hash1 = self.compute_image_hash(image1)
        hash2 = self.compute_image_hash(image2)
        
        # Hamming distance
        distance = self._hamming_distance(hash1, hash2)
        max_distance = len(hash1) * 4
        
        similarity = 1.0 - (distance / max_distance)
        return max(0.0, min(1.0, similarity))
    
    def _compute_pixel_similarity(self, image1: Image.Image, image2: Image.Image) -> float:
        """Compute simple pixel-based similarity."""
        img1_array = np.array(image1.convert('RGB'))
        img2_array = np.array(image2.convert('RGB'))
        
        if img1_array.shape != img2_array.shape:
            return 0.0
        
        # Normalized difference
        diff = np.abs(img1_array.astype(float) - img2_array.astype(float))
        similarity = 1.0 - (np.mean(diff) / 255.0)
        return max(0.0, min(1.0, similarity))
    
    def _hamming_distance(self, hash1: str, hash2: str) -> int:
        """Calculate Hamming distance between two hex strings."""
        if len(hash1) != len(hash2):
            return max(len(hash1), len(hash2)) * 4
        
        distance = 0
        for c1, c2 in zip(hash1, hash2):
            # XOR the hex values and count set bits
            xor = int(c1, 16) ^ int(c2, 16)
            distance += bin(xor).count('1')
        
        return distance
    
    def screens_are_similar(
        self,
        image1: Image.Image,
        image2: Image.Image,
        threshold: Optional[float] = None
    ) -> Tuple[bool, float]:
        """
        Check if two screens are similar enough to reuse cached positions.
        
        Args:
            image1: First screen image
            image2: Second screen image
            threshold: Similarity threshold (uses instance default if None)
        
        Returns:
            Tuple of (is_similar, similarity_score)
        """
        threshold = threshold or self.similarity_threshold
        
        # Try SSIM first if available, fallback to phash
        if SKIMAGE_AVAILABLE:
            similarity = self.compute_similarity(image1, image2, method="ssim")
        else:
            similarity = self.compute_similarity(image1, image2, method="phash")
        
        is_similar = similarity >= threshold
        return is_similar, similarity
    
    def get_screen_hash(self, image: Image.Image, method: str = "phash") -> str:
        """
        Get a hash representation of the screen.
        
        Args:
            image: Screen image
            method: Hash method ('phash', 'ahash', 'md5')
        
        Returns:
            Hash string
        """
        if method == "phash":
            return self.compute_phash(image)
        elif method == "ahash":
            return self.compute_image_hash(image)
        elif method == "md5":
            return self.compute_md5_hash(image)
        else:
            return self.compute_phash(image)  # Default

