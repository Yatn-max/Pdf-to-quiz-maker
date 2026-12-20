
import pymupdf


def image_extraction(
    file_path,
    output_path,
    page_no,
    x_min,
    y_min,
    x_max,
    y_max
):

    pdf = pymupdf.open(file_path)

    try:
        # Select the required page
        page = pdf[page_no - 1]

        width = page.rect.width
        height = page.rect.height

        x_min = x_min * width / 1000
        x_max = x_max * width / 1000

        y_min = y_min * height / 1000
        y_max = y_max * height / 1000

        # Create cropping rectangle
        crop_rect = pymupdf.Rect(
            x_min,
            y_min,
            x_max,
            y_max
        )

        # Crop and convert into an image
        pix = page.get_pixmap(
            clip=crop_rect,
            dpi=300,
            alpha=False
        )

        # Save image
        pix.save(output_path)

        print("Image saved successfully:", output_path)

    finally:
        pdf.close()
