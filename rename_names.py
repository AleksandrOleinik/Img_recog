import os


files_in_samples = os.listdir("samples")

counter = 1

for page in files_in_samples:
    if counter < 10:

        os.rename(f"samples\\{page}",f"samples\\Page_0{counter}.jpg")
    else:
        os.rename(f"samples\\{page}",f"samples\\Page_{counter}.jpg")
        
    counter += 1 