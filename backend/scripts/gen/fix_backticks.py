"""Fix backtick escaping in api.ts"""
path = r'C:\Users\EXOLAP\Desktop\home made\factoryos_v2\frontend\src\lib\api.ts'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace backslash-backtick with just backtick
count = content.count('\\`')
print(f'Found {count} escaped backticks')
content = content.replace('\\`', '`')

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed')
