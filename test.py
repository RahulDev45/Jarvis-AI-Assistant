import google.generativeai as genai

genai.configure(api_key="AIzaSyAp28DiwWg386Gt_OdX4_Bx6XKHJABL7OE")

model = genai.GenerativeModel("models/gemini-2.5-flash")

response = model.generate_content("What is Artificial Intelligence?")
print(response.text)
