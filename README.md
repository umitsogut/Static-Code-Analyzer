# Static Code Analyzer

The project analyzes Python source files and identifies common coding style violations based on PEP 8 guidelines. It supports both individual Python files and entire project directories.

## Features

The analyzer checks for the following 12 types of code style issues:

| Code | Description |
|---|---|
| S001 | Line exceeds 79 characters |
| S002 | Indentation is not a multiple of four |
| S003 | Unnecessary semicolon |
| S004 | Less than two spaces before inline comments |
| S005 | TODO found in comments |
| S006 | More than two blank lines before a code line |
| S007 | Too many spaces after `def` or `class` |
| S008 | Class names should use CamelCase |
| S009 | Function names should use snake_case |
| S010 | Function argument names should use snake_case |
| S011 | Local variable names should use snake_case |
| S012 | Mutable default argument values |

## Technologies Used

- Python 3
- Regular Expressions (`re`)
- Abstract Syntax Trees (`ast`)
- File and directory handling (`os`)
- Command-line arguments (`sys`)

## How to Run

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
```

Navigate to the project directory:

```bash
cd "Static Code Analyzer"
```

Run the analyzer against a single Python file:

```bash
python code_analyzer.py path/to/script.py
```

Analyze an entire directory:

```bash
python code_analyzer.py path/to/project
```

You can also analyze multiple files:

```bash
python code_analyzer.py file1.py file2.py
```

## Example

Input Python code:

```python
class user:
    def PrintName(Name=[]):
        VARIABLE = 10
        print(VARIABLE)
```

Example output:

```text
script.py: Line 1: S008 Class name 'user' should use CamelCase
script.py: Line 2: S009 Function name 'PrintName' should use snake_case
script.py: Line 2: S010 Argument name 'Name' should be snake_case
script.py: Line 2: S012 Default argument value is mutable
script.py: Line 3: S011 Variable 'VARIABLE' in function should be snake_case
```

## Project Information

**Platform:** JetBrains Academy (Hyperskill)  
**Project:** Static Code Analyzer  
**Language:** Python  
**Difficulty:** Intermediate  
**Stages:** 5/5

---

This project was developed for educational purposes to practise Python programming and understand the fundamentals of static code analysis.
