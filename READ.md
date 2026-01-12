# A Simple Tool That Evaluates Investments Against Inflation

-My main goal in designing this interface was this: 
    When I took the engineering economics course, 
    I really wanted a tool to calculate cash flow diagrams. 
    I could have done this in Excel, but I thought it would be more fun to represent cash flow by drawing lines on the interface.

## Features

- Compares multiple investment alternatives.
- - Calculates nominal and real returns for each investment. 
- - Supports investment decisions by considering the inflation rate. 
- - Simple and user-friendly interface (developed with PyQt5).

## Using The Gui

- For example, if I'm interested in a stock on the Istanbul Stock Exchange,
- I need to know that it has the .IS extension.
- The company.IS domain belongs to the company listed on the Istanbul Stock Exchange.

## ScreenShots
![img.png](img.png)
![img_1.png](img_1.png)
![img_2.png](img_2.png)

-Project cash flow table 
![img_3.png](img_3.png) 

-Cash Flow With Lines
![img_4.png](img_4.png)

![img_5.png](img_5.png)


## Notes and Warnings

-This project is still under development. 
-The interface may crash due to various reasons. 
-Priority is given to creating the framework. 
-Calculations such as present and future values on the timeline are not yet complete with the interface.


## Installation

It is recommended to use a Python virtual environment (`.venv`) for this project. Follow the steps below:

### 1. Clone or download the project

```bash
git clone <repo-url>
cd <project-folder>


# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Windows CMD
python -m venv .venv
.\.venv\Scripts\activate.bat

# Mac/Linux
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

python main.py



---

💡 Tip:  

- You can also add a small **warning note**:

```markdown
> ⚠️ Make sure the virtual environment is activated; otherwise PyQt5 and other dependencies may not be found.
