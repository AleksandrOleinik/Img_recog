from ImgProcesser import ImgProcesser
import os

def get_last_image_processed(list_of_dirs:list):
    """
    Expects a folder in format "Page_"N
    
    """
    if list_of_dirs == []:

        return 0
    
    last_dir = list_of_dirs[len(list_of_dirs)-1]
    page_num = int(last_dir.split("_")[1])

    return page_num

def check_if_next_page_processed(output_path:str,page_name:str):
    """
    Checks if the next image is present for the processing  
    """

    list_of_dirs_out:list = os.listdir(output_path)
    next_page_dir_out:str = ""
    
    if list_of_dirs_out == []:
        next_page_dir_out = "".join([page_name,"01"])
    else:
        last_image_processsed:int = get_last_image_processed(list_of_dirs_out)
        if last_image_processsed < 10:
            next_page_num = f"0{last_image_processsed + 1}"
        else:
            next_page_num = last_image_processsed + 1
        next_page_dir_out = f"{page_name}{next_page_num}"
    
    sample_img_path_to_check:str = "\\".join([output_path,"".join([next_page_dir_out,".jpg"])])
   
    if os.path.exists(sample_img_path_to_check):
        return next_page_dir_out
    else:
        return False

def process_image(img_path:str,subfolder:str,ImageProcessor):
    img = ImageProcessor.get_image(img_path)
    img_grayscale = ImageProcessor.turn_img_to_grayscale(img)
    img_gray_cleared = ImageProcessor.apply_threshold(img_grayscale)
    cuts_coordinates = ImageProcessor.find_potential_cuts(img=img_gray_cleared)
    final_cuts = ImageProcessor.find_final_cuts(img_gray_cleared,cuts_coordinates)
    cropped_imgs = ImageProcessor.crop_image(img_gray_cleared,final_cuts)
    image_counter = 1

    for image in cropped_imgs:
        if image_counter < 10: 
            image_name_path = f"line_0{image_counter}.png"
        else:
            image_name_path = f"line_{image_counter}.png"
        ImageProcessor.save_output_image(f"{subfolder}",image,image_name_path)
        image_counter += 1


def split_samples_on_lines():
    OUTPUT_FOLDER:str = "saved_output"
    SAMPLES_FOLDER:str = "samples"
    subfolder:str = ""
    PART_NAME_PAGE:str = "Page_"
    ImageProcessor = ImgProcesser(SAMPLES_FOLDER,OUTPUT_FOLDER)

    #Set the working directory
    os.chdir("C:\\Users\\olein\\Desktop\\Image_recog")

    page_to_process = os.listdir(f"{SAMPLES_FOLDER}")

    for page in page_to_process:

        is_processed = check_if_next_page_processed(OUTPUT_FOLDER,PART_NAME_PAGE)

        last_image_processed = get_last_image_processed(os.listdir(OUTPUT_FOLDER))
        next_image_num =  last_image_processed+1 
        if next_image_num<10:
            next_image_num = f"0{next_image_num}"
            next_image_path = f"{SAMPLES_FOLDER}\\{PART_NAME_PAGE}{next_image_num}.jpg"

        else:
            next_image_path = f"{SAMPLES_FOLDER}\\{PART_NAME_PAGE}{next_image_num}.jpg"

        if os.path.exists(next_image_path) == False:
            print(f"{next_image_path} doesn't exist. \nPlease add an image.")
            return 0

        if is_processed == False:
            subfolder = f"{OUTPUT_FOLDER}\\{PART_NAME_PAGE}{next_image_num}"
            os.mkdir(subfolder)
            process_image(next_image_path,subfolder,ImageProcessor)
        else:
            print("processed")




    
if __name__ == "__main__":
    split_samples_on_lines()


