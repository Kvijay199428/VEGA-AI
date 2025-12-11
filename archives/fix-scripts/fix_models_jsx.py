import os

# Read the file
with open('app/frontend/src/pages/Models.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Keep first 673 lines (before the error)
fixed_lines = lines[:673]

# Add the corrected wizard code
fixed_lines.extend([
    '                    \r\n',
    '                    {/* Local Server Wizard Modal */}\r\n',
    '                    {showLocalServerWizard && (\r\n',
    '                        <LocalServerWizard\r\n',
    '                            onClose={() => setShowLocalServerWizard(false)}\r\n',
    '                            onServerAdded={async (serverId) => {\r\n',
    '                                await loadModelPreferences();\r\n',
    '                                toast.success("Local server registered! Models available in Generator.");\r\n',
    '                            }}\r\n',
    '                        />\r\n',
    '                    )}\r\n',
    '                )}\r\n',
    '            </div>\r\n',
    '        </div>\r\n',
    '    );\r\n',
    '};\r\n',
    '\r\n',
    'export default Models;\r\n'
])

# Write back
with open('app/frontend/src/pages/Models.js', 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print("Fixed Models.js JSX syntax!")
