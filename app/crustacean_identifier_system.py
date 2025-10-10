import cv2
import numpy as np

class CrustaceanIdentifierSystem:
    def __init__(self, img_size=(224, 224), num_classes=5):
        self.img_size = img_size
        self.class_names = ['blue_swimming_crab','mud_crab','tiger_prawn','whiteleg_shrimp','river_crab']

    def extract_color_features(self, image):
        """Extract color-based features from image"""
        if len(image.shape) == 3 and image.shape[2] == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image
        resized = cv2.resize(image_rgb, (64, 64))
        hist_r = cv2.calcHist([resized], [0], None, [32], [0, 256])
        hist_g = cv2.calcHist([resized], [1], None, [32], [0, 256])
        hist_b = cv2.calcHist([resized], [2], None, [32], [0, 256])

        # Calculate mean, standard, std, and skewness of color channels.
        mean_colors = np.mean(resized.reshape(-1, 3), axis=0)
        std_colors = np.std(resized.reshape(-1, 3), axis=0)
        skew_colors = np.array([
            np.mean(((resized[:, :, i] - mean_colors[i]) / std_colors[i])**3)
            for i in range(3)
        ])
        features = np.concatenate([
            hist_r.flatten(), hist_g.flatten(), hist_b.flatten(),
            mean_colors, std_colors, skew_colors
        ])
        
        return features

    def extract_shape_features(self, image):
        """Extract shape-based features from image"""
        # Convert to grayscale for shape analysis
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Resize for consistent feature extraction
        gray_resized = cv2.resize(gray, (128, 128))
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray_resized, (5, 5), 0)
        
        # Threshold to create binary image
        _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        shape_features = []
        
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Basic shape measurements
            area = cv2.contourArea(largest_contour)
            perimeter = cv2.arcLength(largest_contour, True)
            
            # Aspect ratio and extent
            x, y, w, h = cv2.boundingRect(largest_contour)
            aspect_ratio = float(w) / h if h != 0 else 0
            rect_area = w * h
            extent = float(area) / rect_area if rect_area != 0 else 0
            
            # Solidity (convex hull ratio)
            hull = cv2.convexHull(largest_contour)
            hull_area = cv2.contourArea(hull)
            solidity = float(area) / hull_area if hull_area != 0 else 0
            
            # Circularity
            circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter != 0 else 0
            
            # Moments for shape description
            moments = cv2.moments(largest_contour)
            if moments['m00'] != 0:
                # Centroid
                cx = int(moments['m10'] / moments['m00'])
                cy = int(moments['m01'] / moments['m00'])
                # Normalized central moments (Hu moments)
                hu_moments = cv2.HuMoments(moments).flatten()
                # Take log to make them more manageable
                hu_moments = -np.sign(hu_moments) * np.log10(np.abs(hu_moments) + 1e-10)
            else:
                hu_moments = np.zeros(7)
            
            # Equivalent diameter
            equiv_diameter = np.sqrt(4 * area / np.pi) if area > 0 else 0
            
            # Compactness
            compactness = (perimeter ** 2) / (4 * np.pi * area) if area > 0 else 0
            
            # Roundness
            roundness = (4 * np.pi * area) / (perimeter ** 2) if perimeter > 0 else 0
            
            # Eccentricity (using fitted ellipse)
            if len(largest_contour) >= 5:
                ellipse = cv2.fitEllipse(largest_contour)
                major_axis = max(ellipse[1])
                minor_axis = min(ellipse[1])
                eccentricity = np.sqrt(1 - (minor_axis / major_axis) ** 2) if major_axis > 0 else 0
            else:
                eccentricity = 0
            
            # Combine all shape features
            shape_features = [
                area / 10000,  # Normalized area
                perimeter / 1000,  # Normalized perimeter
                aspect_ratio,
                extent,
                solidity,
                circularity,
                equiv_diameter / 100,  # Normalized equivalent diameter
                compactness,
                roundness,
                eccentricity,
                *hu_moments  # 7 Hu moments
            ]
            
        else:
            # If no contours found, return zero features
            shape_features = [0] * 17  # 10 basic features + 7 Hu moments
        
        return np.array(shape_features)

    def extract_texture_features(self, image):
        """Extract texture-based features using Local Binary Pattern (LBP)"""
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        gray_resized = cv2.resize(gray, (64, 64))
        
        # Simple LBP implementation
        def local_binary_pattern(img, radius=1, neighbors=8):
            h, w = img.shape
            lbp = np.zeros((h, w), dtype=np.uint8)
            
            for i in range(radius, h - radius):
                for j in range(radius, w - radius):
                    center = img[i, j]
                    pattern = 0
                    for k in range(neighbors):
                        angle = 2 * np.pi * k / neighbors
                        x = int(i + radius * np.cos(angle))
                        y = int(j + radius * np.sin(angle))
                        if 0 <= x < h and 0 <= y < w:
                            if img[x, y] >= center:
                                pattern |= (1 << k)
                    lbp[i, j] = pattern
            return lbp
        
        lbp = local_binary_pattern(gray_resized)
        
        # Calculate histogram of LBP
        hist, _ = np.histogram(lbp.ravel(), bins=32, range=(0, 256))
        hist = hist.astype(float)
        hist /= (hist.sum() + 1e-10)  # Normalize
        
        # Additional texture features
        # Contrast, homogeneity, energy
        glcm_features = []
        
        # Simple contrast measure
        contrast = np.var(gray_resized)
        
        # Homogeneity (inverse difference moment)
        homogeneity = np.mean(gray_resized) / (np.std(gray_resized) + 1e-10)
        
        # Energy (uniformity)
        energy = np.sum(hist ** 2)
        
        texture_features = np.concatenate([
            hist,  # LBP histogram (32 features)
            [contrast / 1000, homogeneity / 100, energy]  # Additional features (3 features)
        ])
        
        return texture_features

    def extract_combined_features(self, image):
        """Extract combined color, shape, and texture features"""
        color_features = self.extract_color_features(image)
        shape_features = self.extract_shape_features(image)
        texture_features = self.extract_texture_features(image)
        
        # Combine all features
        combined_features = np.concatenate([
            color_features,
            shape_features,
            texture_features
        ])
        
        return combined_features