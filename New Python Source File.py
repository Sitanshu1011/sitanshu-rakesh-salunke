import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import pytesseract
from fpdf import FPDF
import easyocr
import cv2
import numpy as np
import re

# Set Tesseract path (change if needed)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Initialize EasyOCR
reader = easyocr.Reader(['en'], gpu=False)

img_path = ""

# Clean text
def clean_text(text):
    text = re.sub(r'[^a-zA-Z0-9.,?!\n ]', '', text)
    text = re.sub(r'\s+', ' ', text)
    sentences = re.split(r'(?<=[.!?]) +', text)
    return "\n".join(sentence.strip().capitalize() for sentence in sentences if len(sentence) > 5)


# Upload image
def upload_image():
    global img_path
    img_path = filedialog.askopenfilename()

    if img_path == "":
        return

    img = Image.open(img_path)
    img = img.resize((250, 250))
    img = ImageTk.PhotoImage(img)

    panel.config(image=img)
    panel.image = img


# AI OCR with preprocessing
def convert_ai():
    global img_path

    if img_path == "":
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, "Please upload an image first.")
        return

    try:
        img = cv2.imread(img_path)

        # Preprocessing
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        kernel = np.array([[0,-1,0], [-1,5,-1], [0,-1,0]])
        gray = cv2.filter2D(gray, -1, kernel)

        gray = cv2.convertScaleAbs(gray, alpha=2, beta=30)
        gray = cv2.medianBlur(gray, 3)

        thresh = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11, 2
        )

        result = reader.readtext(thresh, detail=0)
        raw_text = " ".join(result)

        text = clean_text(raw_text)

        if text.strip() == "":
            text = "No readable text detected."

        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, text)

    except Exception as e:
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, f"Error: {e}")


# Tesseract OCR fallback
def convert_tesseract():
    global img_path

    if img_path == "":
        return

    try:
        img = Image.open(img_path).convert("RGB")
        text = pytesseract.image_to_string(img)

        text = clean_text(text)

        if text.strip() == "":
            text = "No text detected."

        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, text)

    except Exception as e:
        text_box.insert(tk.END, f"Error: {e}")


# Copy text
def copy_text():
    root.clipboard_clear()
    root.clipboard_append(text_box.get("1.0", tk.END))


# Save as TXT
def save_txt():
    text = text_box.get("1.0", tk.END)
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(text)


# Save as PDF
def save_pdf():
    text = text_box.get("1.0", tk.END)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for line in text.split("\n"):
        pdf.cell(0, 10, line, ln=True)

    pdf.output("output.pdf")


# UI
root = tk.Tk()
root.title("Smart OCR AI")
root.geometry("700x750")
root.configure(bg="#1e1e1e")

btn_upload = tk.Button(root, text="Upload Image", command=upload_image,
                       bg="#00adb5", fg="white", font=("Arial", 12))
btn_upload.pack(pady=10)

panel = tk.Label(root, bg="#1e1e1e")
panel.pack()

btn_ai = tk.Button(root, text="Convert (AI OCR)", command=convert_ai,
                   bg="#00adb5", fg="white", font=("Arial", 12))
btn_ai.pack(pady=10)

btn_tesseract = tk.Button(root, text="Convert (Tesseract)", command=convert_tesseract,
                          bg="#393e46", fg="white")
btn_tesseract.pack(pady=5)

text_box = tk.Text(root, height=20, width=75,
                   bg="#222831", fg="white", insertbackground="white")
text_box.pack(pady=10)

btn_copy = tk.Button(root, text="Copy Text", command=copy_text,
                     bg="#393e46", fg="white")
btn_copy.pack(pady=5)

btn_txt = tk.Button(root, text="Save as TXT", command=save_txt,
                    bg="#393e46", fg="white")
btn_txt.pack(pady=5)

btn_pdf = tk.Button(root, text="Save as PDF", command=save_pdf,
                    bg="#393e46", fg="white")
btn_pdf.pack(pady=5)

root.mainloop()