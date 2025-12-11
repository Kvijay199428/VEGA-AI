import os

# Read the file
with open('app/frontend/src/pages/Models.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find where the JSX return ends - should be around line 450
# The file should end with proper closing tags for the return statement

# Keep everything up to line 672 (before "export default Models;")
fixed_lines = lines[:672]

# Add proper closing tags
fixed_lines.extend([
    '                )}\\r\\n',  # Close the loading check conditional
    '            </div>\\r\\n',  # Close inner div
    '        </div>\\r\\n',  # Close outer div
    '    );\\r\\n',  # Close return statement
    '};\\r\\n',  # Close component function
    '\\r\\n',
    'export default Models;\\r\\n'
])

# Write back
with open('app/frontend/src/pages/Models.js', 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print("Fixed Models.js JSX closing tags!")
