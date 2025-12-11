import os

# Read the file
with open('app/frontend/src/pages/Models.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove the malformed line 673 and everything after it
# Find where "</Tabs>" ends
tabs_end = content.rfind('</Tabs>')
if tabs_end != -1:
    # Keep everything up to and including </Tabs>
    fixed_content = content[:tabs_end + len('</Tabs>')]
    
    # Add proper closing with actual newlines (not escaped)
    fixed_content += '\n'
    fixed_content += '                )}\n'
    fixed_content += '            </div>\n'
    fixed_content += '        </div>\n'
    fixed_content += '    );\n'
    fixed_content += '};\n'
    fixed_content += '\n'
    fixed_content += 'export default Models;\n'
    
    # Write back
    with open('app/frontend/src/pages/Models.js', 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    print("Fixed Models.js - removed escape sequences!")
else:
    print("ERROR: Could not find </Tabs>")
