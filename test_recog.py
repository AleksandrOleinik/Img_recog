import os
import cv2
import numpy as np
import inspect
import matplotlib.pyplot as plt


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

def save_output_image(folder_path:str = None, image:np.ndarray= None, name:str = None) -> None:

    if folder_path is None or image is None or name is None:
        print(f"Image can't be saved in {inspect.currentframe().f_code.co_name}")
        return
    path_to_save = os.path.join(folder_path,name)
    print(path_to_save)
    cv2.imwrite(path_to_save,image)

def apply_threshold(img:np.ndarray = None) -> np.ndarray:

    img_cleared = cv2.adaptiveThreshold(src=img_grayscale, #Image to apply threshold
                                         maxValue=255, #Value assigned to a pixel if the threshold is passed
                                         adaptiveMethod=cv2.ADAPTIVE_THRESH_GAUSSIAN_C, #Method of the threshold
                                         thresholdType=cv2.THRESH_BINARY, # type of the threshold
                                         blockSize=21, # block size for calucation the threshold
                                         C=18)  # Substract a constant from calculated threshold
    
    img_cleared2 = cv2.adaptiveThreshold(src=img_grayscale, #Image to apply threshold
                                         maxValue=255, #Value assigned to a pixel if the threshold is passed
                                         adaptiveMethod=cv2.ADAPTIVE_THRESH_MEAN_C, #Method of the threshold
                                         thresholdType=cv2.THRESH_BINARY, # type of the threshold
                                         blockSize=41, # block size for calucation the threshold
                                         C=18)  # Substract a constant from calculated threshold

    combined = cv2.bitwise_and(src1=img_cleared,src2=img_cleared2,)
    return combined


def split_lines(img: np.ndarray = None, original_img: np.ndarray = None) -> np.ndarray:
    
    pixels_sum_row = np.sum(axis=1,a=img)
    
    normalized_pixels_sum_row = normalize_data(pixels_sum_row)
    plt.plot(normalized_pixels_sum_row)
    plt.show()
    
def normalize_data(array:np.ndarray = None) -> np.ndarray:

    mean = array.mean()
    std = array.std()
    normalized_data = (array-mean)/std

    if normalized_data.min() < 0:
        normalized_data = normalized_data - normalized_data.min()
    
    normalized_data = np.round(a=normalized_data,decimals=4)

    return normalized_data

output_folder_path = "saved_output"
img = get_image("photo.jpg")
    
img_grayscale = turn_img_to_grayscale(img=img)

img_gray_cleared = apply_threshold(img_grayscale)

split_lines(img_gray_cleared)

#save_output_image(output_folder_path,image=img_to_cut,name="grayscale_cleared.png")