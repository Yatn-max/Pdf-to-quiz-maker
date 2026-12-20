from backend.image_extractor import image_extraction
import json
import os

with open("output/quiz_data.json",encoding = "utf-8") as file:
    question_data = json.load(file)

os.makedirs("images",exist_ok = True)



total_questions = len(question_data)

for i in range(total_questions):
    if question_data[i]["diagram_present"] == True:
        output_path = "images/" + str(question_data[i]["question_number"]) + ".png"
        page_no = question_data[i]["page_number"]
        x_min  = question_data[i]["bounding_box"]["x_min"]
        y_min  = question_data[i]["bounding_box"]["y_min"]
        x_max  = question_data[i]["bounding_box"]["x_max"]
        y_max  = question_data[i]["bounding_box"]["y_max"]
        image_extraction("actual_pdf2.pdf",output_path,page_no,x_min,y_min,x_max,y_max)

        question_data[i]["image_path"] = output_path
    else:
        question_data[i]["image_path"] = None


with open("output/quiz_data.json","w",encoding = "utf-8") as file:
    json.dump(question_data,file,indent = 4,ensure_ascii= False)

print("Image paths added to json ")






