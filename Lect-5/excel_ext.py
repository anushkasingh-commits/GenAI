import pandas as pd 

path = "/Users/anushkasingh/GenAI/Lect-5/samplePDF/students_sample_data.xlsx"
df = pd.read_excel(path)
# print(df)

# print (dir(pd))

sheets = pd.read_excel(path, sheet_name=None)
print(sheets.keys())