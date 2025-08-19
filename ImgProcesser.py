import os
import cv2
import numpy as np
import inspect
import matplotlib.pyplot as plt

class ImgProcesser():

    def __init__(self,samples_folder_path:str,
                 output_folder_path:str):
        self.samples_folder_path = samples_folder_path
        self.output_folder_path = output_folder_path
    
    # Read and display the image
    @staticmethod
    def get_image(image_path: str = None) -> np.ndarray:

        if image_path == "":
            print("No path passed")
            return None

        image = cv2.imread(image_path, cv2.IMREAD_COLOR)

        if image is None:
            print(f"Error: Cannot load image from {image_path}")
            return None

        return image


    @staticmethod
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
    @staticmethod
    def turn_img_to_grayscale(img:np.ndarray = None) -> np.ndarray:
        if img is None:
            print(f"No image passed for {inspect.currentframe().f_code.co_name}")
            return None
        img_gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY) #Had colorChange originally 
        return img_gray
    
    @staticmethod
    def save_output_image(folder_path:str = None, image:np.ndarray= None, name:str = None) -> None:

        if folder_path is None or image is None or name is None:
            print(f"Image can't be saved in {inspect.currentframe().f_code.co_name}")
            return
        path_to_save = os.path.join(folder_path,name)
        print(path_to_save)
        cv2.imwrite(path_to_save,image)

    @staticmethod
    def apply_threshold(img:np.ndarray = None) -> np.ndarray:
        temp_img = img.copy()
        img_cleared = cv2.adaptiveThreshold(src=temp_img, #Image to apply threshold
                                             maxValue=255, #Value assigned to a pixel if the threshold is passed
                                             adaptiveMethod=cv2.ADAPTIVE_THRESH_GAUSSIAN_C, #Method of the threshold
                                             thresholdType=cv2.THRESH_BINARY, # type of the threshold
                                             blockSize=21, # block size for calucation the threshold
                                             C=18)  # Substract a constant from calculated threshold

        img_cleared2 = cv2.adaptiveThreshold(src=temp_img, #Image to apply threshold
                                             maxValue=255, #Value assigned to a pixel if the threshold is passed
                                             adaptiveMethod=cv2.ADAPTIVE_THRESH_MEAN_C, #Method of the threshold
                                             thresholdType=cv2.THRESH_BINARY, # type of the threshold
                                             blockSize=41, # block size for calucation the threshold
                                             C=18)  # Substract a constant from calculated threshold

        combined = cv2.bitwise_and(src1=img_cleared,src2=img_cleared2,)
        return combined

    @staticmethod
    def find_potential_cuts(img: np.ndarray = None) -> np.ndarray:

        pixels_sum_row = np.sum(axis=1,a=img)

        normalized_pixels_sum_row = ImgProcesser.normalize_data(pixels_sum_row)

        first_dif_norm_pix_sum_row = np.diff(normalized_pixels_sum_row.copy())

        std = np.std(first_dif_norm_pix_sum_row)

        potential_cuts = []
        positions = []
        position = 0

        for value in first_dif_norm_pix_sum_row:

            if value > std:
                potential_cuts.append((round(float(value),2),position))
                positions.append(position)
            position += 1
        std_dif_positions = np.std(np.diff(positions))

        cuts = []
        range_of_cut = []

        for pos in range(0,len(potential_cuts)-1):#-1#change here

            curr_cut = potential_cuts[pos]
            
            padding = 0

            if pos == len(potential_cuts):
                next_cut = potential_cuts[pos] + 1
            else:
                next_cut = potential_cuts[pos+1]

            if next_cut[1] - curr_cut[1] < std_dif_positions:
                range_of_cut.append(curr_cut[1]+padding)
            else:
                if range_of_cut != []:
                    cuts.append(int(round(np.average(range_of_cut),0)))
                range_of_cut=[]    

        return cuts

    @staticmethod
    def normalize_data(array:np.ndarray = None) -> np.ndarray:

        mean = array.mean()
        std = array.std()
        normalized_data = (array-mean)/std

        if normalized_data.min() < 0:
            normalized_data = normalized_data - normalized_data.min()

        normalized_data = np.round(a=normalized_data,decimals=4)

        return normalized_data
    
    @staticmethod
    def estimate_line_coordinates(img:np.ndarray = None):

        amount_of_lines = 9
        count_rows_of_pixels = len(img)
        amount_of_pixels_between_lines = int(round(count_rows_of_pixels/amount_of_lines,0))
        move_line_by = amount_of_pixels_between_lines
        lines_cordinates:list = []

        for line in range(0,amount_of_lines):

        
            lines_cordinates.append(move_line_by)
            move_line_by += amount_of_pixels_between_lines

        return lines_cordinates
    
    @staticmethod
    def find_final_cuts(img:np.ndarray = None,cuts=None):
        cuts_copy = cuts.copy()
   
        amount_of_cuts = len(cuts_copy)
        height_of_img = len(img)

        height_of_line = height_of_img/amount_of_cuts
        padding = round(height_of_line/2,0)

        final_cuts = []
        upper_cut = 0
        bottom_cut = 0

        for i,cut in enumerate(cuts_copy):

            if i == len(cuts_copy)-1:
                bottom_cut = height_of_img
            else:
                bottom_cut = cut+padding
                upper_cut = cuts_copy[i-1]

            if i == 0:
                upper_cut = 0
                bottom_cut = cut + padding

            final_cuts.append((upper_cut,int(round(bottom_cut,0))))

        return final_cuts
    
    @staticmethod
    def crop_image(src_image,cuts_coordinates):
        croped_imgs = []
        for (start,end) in cuts_coordinates:
            line = src_image[start:end,:]
            croped_imgs.append(line.copy())
        return croped_imgs



    