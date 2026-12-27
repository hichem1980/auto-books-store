import os
import json
import time
from datetime import datetime
from google import genai
from fpdf import FPDF

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def clean_text(text):
    replacements = {
        "—": "-", "–": "-", "’": "'", "‘": "'",
        "“": '"', "”": '"', "…": "...", "•": "*"
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "ignore").decode("latin-1")

prompt = """
Act as a bestselling digital product creator. Create a practical, high-value mini-guide (ebook) in English on a trending topic (e.g., AI productivity, personal finance, remote work, or self-improvement).
Return ONLY a valid JSON object with this exact structure, no markdown formatting:
{
  "title": "Catchy Book Title",
  "subtitle": "Clear Value Proposition Subtitle",
  "description": "Compelling 3-sentence sales description for Gumroad",
  "chapters": [
    {"heading": "Chapter 1 Title", "content": "Detailed, actionable advice (around 250 words)."},
    {"heading": "Chapter 2 Title", "content": "Detailed, actionable advice (around 250 words)."},
    {"heading": "Chapter 3 Title", "content": "Detailed, actionable advice (around 250 words)."},
    {"heading": "Chapter 4 Title", "content": "Detailed, actionable advice (around 250 words)."},
    {"heading": "Chapter 5 Title", "content": "Actionable checklist and conclusion (around 200 words)."}
  ]
}
Use standard ASCII characters only.
"""

models_to_try = ['gemini-3.5-flash-lite', 'gemini-3.5-flash']
response = None

for attempt in range(4):
    model_name = models_to_try[attempt % len(models_to_try)]
    try:
        print(f"Trying {model_name} (Attempt {attempt + 1})...")
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        break
    except Exception as e:
        print(f"Busy, waiting 15s... ({e})")
        time.sleep(15)

if not response:
    raise RuntimeError("All models busy after retries.")

raw_text = response.text.strip().removeprefix("```json").removesuffix("```").strip()
book_data = json.loads(raw_text)

title = clean_text(book_data["title"])
subtitle = clean_text(book_data["subtitle"])
description = clean_text(book_data["description"])

class PDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(128)
            self.cell(0, 10, title, align="R", new_x="LMARGIN", new_y="NEXT")

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)

# Cover Page
pdf.add_page()
pdf.set_fill_color(30, 41, 59)
pdf.rect(0, 0, 210, 297, 'F')
pdf.set_y(100)
pdf.set_font("Helvetica", "B", 26)
pdf.set_text_color(255, 255, 255)
pdf.multi_cell(0, 12, title, align="C")
pdf.ln(10)
pdf.set_font("Helvetica", "", 14)
pdf.set_text_color(203, 213, 225)
pdf.multi_cell(0, 8, subtitle, align="C")

# Chapters
for chapter in book_data["chapters"]:
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(0, 10, clean_text(chapter["heading"]))
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(51, 65, 85)
    pdf.multi_cell(0, 7, clean_text(chapter["content"]))

os.makedirs("output", exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
pdf_filename = f"output/ebook_{timestamp}.pdf"
meta_filename = f"output/meta_{timestamp}.json"

pdf.output(pdf_filename)
with open(meta_filename, "w", encoding="utf-8") as f:
    json.dump({"title": title, "description": description, "file": pdf_filename}, f, indent=2)

print("Generated successfully:", pdf_filename)
