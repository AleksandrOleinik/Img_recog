from processer import Processer
import os
import shutil as sh
import json
import streamlit as st


class  Mapper():

    def __init__(self):
        self.SUBFOLDERS_PATH = "saved_output"
        self.MAPPING_PROCESS = "last_mapping_save.json"
        self.MAPPED_PAGES = "mapped_pages_data.json"
        self.STATIC = "static"
        self.pr = Processer(mapping_process=self.MAPPING_PROCESS,
                         mapped_pages=self.MAPPED_PAGES)
        
    def get_list_of_page_samples(self):
        """Return a list a page names in the processed samples_folder"""
        list_of_pages = os.listdir(self.SUBFOLDERS_PATH)
        return list_of_pages
    
    def get_list_of_lines(self,page_name:str):
        """Returns a list of lines for a given page"""
        list_of_lines = os.listdir(os.path.join(self.SUBFOLDERS_PATH,page_name))
        
        return list_of_lines
    
    def move_page_to_static(self,page_path:str):
        list_of_lines = os.listdir(page_path)
        
        for line in list_of_lines:
            src = os.path.join(page_path,line)
            dest = os.path.join(self.STATIC,line)
            sh.copy(src,dest)
        

    def clear_static(self):
        for file in os.listdir(self.STATIC):
            os.remove(os.path.join(self.STATIC,file))

    def is_line_processed(self,line_name:str):

        if line_name in self.get_list_of_lines():
            return True
        else:
            return False


    def is_page_ready_to_process(self,page_name:str):
        """Checking if page in is splitted in lines and existing in samples"""
        pages = self.get_list_of_page_samples()

        if page_name in pages:
            return True
        else: 
            return False
    
    def set_new_processing_page(self,page_name:str):
        lines = self.get_list_of_lines(page_name)
        last_line = lines[0]
        end_line = lines[-1]

        with open(self.MAPPING_PROCESS,'r',encoding="utf-8") as f:
            data = json.load(f)
        
        data["last_line"] = last_line
        data["end_line"] = end_line
        data["last_page"] = page_name
        
        with open(self.MAPPING_PROCESS,'w',encoding="utf-8") as f:
            json.dump(data,f,indent=4)
    
    def update_processing_line(self, line_name: str) -> None:
        """Updates a 'last_line' in 'last_processing_save.json' """
        with open(self.MAPPING_PROCESS, 'r',encoding="utf-8") as f:
            data = json.load(f)

        data["last_line"] = line_name

        with open(self.MAPPING_PROCESS, 'w',encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    
    def get_next_page_name(self,curr_page_name:str):

        pages = self.get_list_of_page_samples()

        page_index = pages.index(curr_page_name)

        if page_index == int(len(pages)-1):
            return False
        else:
            return pages[page_index+1]

    def is_any_page_processed(self):
        """Check if any page was already processed if so returns the last processed page and its last line"""
        last_processed_page = self.pr.get_last_processing_page()
        last_processed_line = self.pr.get_last_processing_line()
        
        if last_processed_line == "line_-01" or last_processed_page=="Page_-01":
            return False,False
        else:\
            return last_processed_page,last_processed_line
    
    def add_new_mapping(self,text):

        page = self.pr.get_last_processing_page()
        line = self.pr.get_last_processing_line()


        mapped_data = self.pr.get_mapped_data()
        list_of_mapped_pages = mapped_data.keys()

        if page in list_of_mapped_pages:
            #page was started but not sure if finished
            page_data = mapped_data[page]

            if line in page_data.keys():
                print("Line was already mapped")
                return False
        
            page_data[line] = text
            mapped_data[page] = page_data

        else:
            #start mapping new page
            new_entry = {line:text}
            mapped_data[page] = new_entry

        with open(self.MAPPED_PAGES, 'w',encoding="utf-8") as f:
            json.dump(mapped_data,f,indent=4,ensure_ascii=False)
            print("line mapped")

    def next_image_to_show(self):
        #check if stored for processing is processed
        last_processed_page,last_processed_line = self.is_any_page_processed()

        
        if last_processed_line == False and last_processed_page == False:
            #Nothing was processed yet, so proceed with "Page_01, line_0"

            self.move_page_to_static(os.path.join(self.SUBFOLDERS_PATH,"Page_01"))

            self.set_new_processing_page("Page_01")
            return os.path.join(self.STATIC,os.listdir(self.STATIC)[0])

        if self.pr.is_page_mapped(last_processed_page):
            #page was in the processing but now not sure if finished
            print("Output here1: page was in the processing but now not sure if finished")
            list_of_lines = self.get_list_of_lines(last_processed_page)

            #checking if the page is fully processed
            if list_of_lines.index(last_processed_line) == len(list_of_lines)-1:
                #go to next page first line
                print("Went for setting the new page fully")

                next_page_name = self.get_next_page_name(last_processed_page)

                #check if new page can be assigned
                if next_page_name:
                    self.set_new_processing_page(next_page_name)
                    self.clear_static()
                    self.move_page_to_static(os.path.join(self.SUBFOLDERS_PATH,next_page_name))

                    return os.path.join(self.STATIC,
                                        self.pr.get_last_processing_line())
                else:
                    print("Everything was processed")
                    #Every available page was processed
                    return False    
            else:
                #proceeds to return next line for processing
                print("proceeds to return next line for processing")
                lines = self.get_list_of_lines(last_processed_page)
                last_line_index = lines.index(last_processed_line)
                self.update_processing_line(lines[last_line_index+1])

                return os.path.join(self.STATIC,self.pr.get_last_processing_line())
        
        else:
            #page wasn't mapped
            print("Output here1: page was in the processing but now not sure if finished")
            list_of_lines = self.get_list_of_lines(last_processed_page)

            #checking if the page is fully processed
            if list_of_lines.index(last_processed_line) == len(list_of_lines)-1:
                #go to next page first line
                print("Went for setting the new page fully")

                next_page_name = self.get_next_page_name(last_processed_page)

                #check if new page can be assigned
                if next_page_name:
                    self.set_new_processing_page(next_page_name)
                    self.clear_static()
                    self.move_page_to_static(os.path.join(self.SUBFOLDERS_PATH,next_page_name))

                    return os.path.join(self.STATIC,
                                        self.pr.get_last_processing_line())
                else:
                    print("Everything was processed")
                    #Every available page was processed
                    return False    
            else:
                #proceeds to return next line for processing
                print("proceeds to return next line for processing")
                lines = self.get_list_of_lines(last_processed_page)
                last_line_index = lines.index(last_processed_line)
                self.update_processing_line(lines[last_line_index+1])

                return os.path.join(self.STATIC,self.pr.get_last_processing_line())

            


  