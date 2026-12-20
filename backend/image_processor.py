from backend.image_extractor import image_extraction
import os


def process_question_images(question_data, pdf_path):

    os.makedirs("images", exist_ok=True)

    for question in question_data:

        if question["diagram_present"]:

            output_path = (
                "images/" +
                str(question["question_number"]) +
                ".png"
            )

            page_no = question["page_number"]

            bounding_box = question["bounding_box"]

            x_min = bounding_box["x_min"]
            y_min = bounding_box["y_min"]
            x_max = bounding_box["x_max"]
            y_max = bounding_box["y_max"]

            image_extraction(
                pdf_path,
                output_path,
                page_no,
                x_min,
                y_min,
                x_max,
                y_max
            )

            question["image_path"] = output_path

        else:
            question["image_path"] = None

    return question_data