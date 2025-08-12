# Python Code Obfuscator 🛡️

![Python](https://img.shields.io/badge/Python-3.7%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![GUI](https://img.shields.io/badge/GUI-Tkinter-purple)

A powerful and configurable obfuscator for Python scripts that protects your source code while maintaining functionality. Offers both **CLI** and **GUI** interfaces.

---

## Features ✨

### 🔒 Multi-Layer Obfuscation
- **Variable/Function Renaming**: Scope-aware identifier randomization
- **String Encryption**: Base64-encoded strings with runtime decoding
- **Dummy Code Injection**: Adds meaningless variables/operations
- **Full Compression**: Optional script compression + base64 encoding

### 🧠 Intelligent Analysis
- Preserves `_private` members and special names (`self`, `cls`)
- Skips renaming common library identifiers
- Handles nested scopes and global variables safely
- Fallback mechanisms for compatibility

### 🎚️ 4 Obfuscation Levels
1. **Basic**: Variable renaming only  
2. **Medium**: + String obfuscation  
3. **Advanced**: + Dummy code injection  
4. **Maximum**: + Full script compression  

---

## Installation 📦

```bash
git clone https://github.com/yourusername/python-obfuscator.git
cd python-obfuscator
```

*Optional:* Install `astor` for better code generation:
```bash
pip install astor
```

---

## Usage 🚀

### GUI Version (Recommended)
```bash
python ui.py
```
![GUI Screenshot](https://i.imgur.com/example.png)  
*Dark-themed interface with progress tracking*

### Command Line
```bash
python obf.py input.py -o output.py -l 2
```
| Argument | Description                          |
|----------|--------------------------------------|
| `input`  | Input Python file                    |
| `-o`     | Output file (default: *_obfuscated.py)|
| `-l`     | Obfuscation level (1-4)              |

---

## Technical Details 🔧

### How It Works
1. Parses code into an **Abstract Syntax Tree (AST)**
2. Performs scope-aware analysis
3. Applies transformations at the AST level
4. Regenerates working Python code

### Safety Features
✅ Preserves original functionality  
✅ Skips problematic cases (f-strings, etc.)  
✅ Conservative renaming strategy  

---

## Limitations ⚠️
- Not 100% irreversible (no obfuscator is)
- May not work with extremely dynamic code
- Large scripts at level 4 may have startup overhead

---

## License 📜
MIT License - Free for personal and commercial use.

---

*Protect your Python code with confidence!* 💪

--- 

This README:
- Uses modern GitHub formatting
- Includes badges for key info
- Has clear sections with emojis
- Shows both GUI and CLI usage
- Provides technical transparency
- Manages expectations with limitations

Would you like me to add any additional sections like:
- Contribution guidelines?
- Example before/after code comparisons?
- Performance metrics?
