import os
import cv2
import numpy as np
import inspect


# Read and display the image
def get_image(image_path: str = None) -> np.ndarray:
    
    if image_path == "":
        print("No path passed")
        return None
    
    image = cv2.imread(image_path, cv2.IMREAD_COLOR)
    
    if image is None:
        print(f"Error: Cannot load image from {image_path}")
        return None

    return image



def display_image(image:np.ndarray = None):

    if image is None:
        print(f"No image passed for {inspect.currentframe().f_code.co_name}")
        return
    cv2.namedWindow("Image",flags=cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Image",500,250)
    cv2.imshow("Image", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows() 


#turn image to a gray scale
def turn_img_to_grayscale(img:np.ndarray = None) -> np.ndarray:
    if img is None:
        print(f"No image passed for {inspect.currentframe().f_code.co_name}")
        return None
    img_gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY) #Had colorChange originally 
    return img_gray


img = get_image("photo.jpg")

display_image(img)
    
img_grayscale = turn_img_to_grayscale()

display_image(img_grayscale)