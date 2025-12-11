import os

# Read the file
with open('app/frontend/src/pages/Models.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove LocalServerWizard import
content = content.replace('\nimport LocalServerWizard from "@/components/LocalServerWizard";', '')

# Remove wizard state
content = content.replace('''    
    // Local server wizard state
    const [showLocalServerWizard, setShowLocalServerWizard] = useState(false);''', '')

# Remove wizard component at the end
lines = content.split('\n')
new_lines = []
skip_until_export = False

for line in lines:
    if '{/* Local Server Wizard Modal' in line:
        skip_until_export = True
        continue
    if skip_until_export:
        if line.strip().startswith('export default'):
            skip_until_export = False
        else:
            continue
    new_lines.append(line)

# Write back
with open('app/frontend/src/pages/Models.js', 'w', encoding='utf-8') as f:
    f.write('\n'.join(new_lines))

print("Cleaned Models.js - removed wizard integration!")
