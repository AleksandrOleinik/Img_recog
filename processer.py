import os
import json


class Processer():

    def __init__(self,mapping_process:str,mapped_pages:str):
        self.process_file_path = mapping_process
        self.mapped_file_path = mapped_pages

    def get_mapping_process_data(self):
        with open(self.process_file_path,'r',encoding="utf-8") as f:
           process_data = json.load(f)
        return process_data
    
    def get_last_processing_page(self)->str:
        """Return the last page from processing"""
        data = self.get_mapping_process_data()
        last_page = data["last_page"]
        return last_page
    
    def get_last_processing_line(self)->str:
        """Returns last processed line of a page"""
        data = self.get_mapping_process_data()
        last_line = data["last_line"]
        return last_line
    
    def get_last_processing_end_line(self)->str:
        """Returns the end line of the last processsing page"""
        data = self.get_mapping_process_data()
        amount_of_lines = data["end_line"]
        return amount_of_lines

    def get_mapped_data(self)->dict:
        """Returns entire json with mapping"""
        with open(self.mapped_file_path,'r',encoding="utf-8") as f:
            mapped_data = json.load(f)
        return mapped_data
    
    def get_last_mapped_page(self)->dict:
        """Returns a last mapped page dictionary"""
        data = self.get_mapped_data()
        last_page_name = list(data.keys())[len(data)-1]
        last_page_mapped = data[last_page_name]
        return last_page_mapped
    
    def get_last_mapped_line(self):
        last_mapped_page = self.get_last_mapped_page()
        last_line_mapped = list(last_mapped_page.keys())[len(last_mapped_page)-1]
        return last_line_mapped
    
    def is_page_mapped(self,page_name:str)->bool:
        """Checking if page is mapped"""
        
        mapped_data = self.get_mapped_data()

        if page_name in list(mapped_data.keys()):
            return True
        else:
            return False
        
    def is_line_mapped(self,page:dict, line_name:str)->bool:
        
            if line_name in list(page.keys()):
                return True
            else:
                return False
    